"""每日匹配推荐邮件。

由 Render Cron Job 每天定时调用：

    python manage.py send_daily_emails

业务规则
========

1. **收件人**：所有 ``membership_level >= 2``（Silver/Gold）且 ``status='active'``
   且会员未过期、邮箱已验证（``is_verified=True``）的客户。
2. **必须填问卷**：收件人若未在 ``client_expectation_criteria_weights`` 表中
   选择任何 ``weight >= 1`` 的期望条件，则跳过（视作未填问卷）。
3. **候选人池**：所有 ``status='active'`` 且 ``ClientAnswers.is_current=True`` 至少
   有一条的客户（即也填过自我问卷）。
4. **只推 100% 匹配**：评分使用项目既有的 :func:`views._compute_match_score`，
   只发分数等于 100 的候选人；没有匹配也会发一封「今日暂无完美匹配」的友好邮件。
5. **不去重**：同一对（收件人, 候选人）每日可以重复推送，简单优先。

参数
====

``--dry-run``        只打印每个收件人会收到几个匹配，不实际发邮件。
``--email EMAIL``    覆盖收件邮箱，把所有邮件都发到指定地址（调试用）。
``--max-per-run N``  本次最多处理 N 个收件人，避免一次性占满 SMTP 配额。
``--limit N``        每位收件人最多展示 N 个候选人（默认 6）。

设计说明
========

- **复用 views 里既有的匹配逻辑**：``_load_criteria_rows`` / ``_fetch_candidate_answers_map``
  / ``_compute_match_score`` 都从 views.py 直接 import，不重写。
- **同步发信**：在 cron 进程里用 ``mail.get_connection()`` 复用同一条 SMTP
  连接串行发送，避免后台 daemon 线程被进程退出打断。单封失败不阻断后面。
- **头像 URL**：始终走 :func:`views.get_visible_avatar_url`（带 ``photos_public``
  隐私开关），并兜底拼成绝对 URL；缺失时使用内联 data-URI SVG 占位符，不
  依赖任何外部 placeholder 服务。
"""
from __future__ import annotations

import base64
import hashlib
import logging
import os
from functools import lru_cache
from io import BytesIO
from typing import Iterable, List, Optional
from urllib.parse import urlparse

from django.conf import settings
from django.core import mail
from django.core.mail import EmailMultiAlternatives
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.template.loader import render_to_string
from django.utils import timezone

from holy_marriage_backend.business.models import (
    Clients,
    ClientAnswers,
    ClientProfiles,
)
# 复用 views.py 里既有的匹配核心逻辑，不重写
from holy_marriage_backend.business.api.views import (
    _compute_match_score,
    _fetch_candidate_answers_map,
    _load_criteria_rows,
    get_visible_avatar_url,
)

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - Pillow 由 Wagtail 间接安装，理论上一定可用
    Image = ImageDraw = ImageFont = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------ helpers ---

# 与邮件主色调匹配的一组温暖色，按候选人名字 hash 循环选用。
_AVATAR_PALETTE = (
    "#8b2c1f",  # 深酒红（品牌主色）
    "#c45a3a",  # 橙红
    "#a04030",
    "#d97550",
    "#7a3a20",
    "#b04535",
)

# 兜底的最小 SVG 占位符。仅当 Pillow 不可用且字体加载也失败时才会用到。
_SVG_PLACEHOLDER = (
    "data:image/svg+xml;base64,"
    "PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyMD"
    "AgMjAwIj48Y2lyY2xlIGN4PSIxMDAiIGN5PSIxMDAiIHI9IjEwMCIgZmlsbD0iI2ZkZjZmMSIv"
    "PjxjaXJjbGUgY3g9IjEwMCIgY3k9IjgwIiByPSIzMiIgZmlsbD0iI2M0NWEzYSIvPjxwYXRoIG"
    "Q9Ik00MCAxNzhjMC0zMyAyNy01OCA2MC01OHM2MCAyNSA2MCA1OCIgZmlsbD0iI2M0NWEzYSIv"
    "Pjwvc3ZnPg=="
)

# 字体搜索路径：Linux 容器（Render）/ macOS / Windows 都覆盖。
# Pillow 的 truetype() 既接受全路径也接受文件名（在系统字体目录里查找）。
_FONT_CANDIDATES = (
    "DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "Arial.ttf",
)

_MEMBERSHIP_LABELS = {2: "Silver", 3: "Gold"}


def _pick_avatar_color(seed: str) -> str:
    """根据 seed 字符串确定性挑色，确保同一个名字始终拿到同一颜色。"""
    if not seed:
        return _AVATAR_PALETTE[0]
    digest = hashlib.md5(seed.encode("utf-8", errors="ignore")).hexdigest()
    idx = int(digest, 16) % len(_AVATAR_PALETTE)
    return _AVATAR_PALETTE[idx]


def _first_ascii_letter(s: str) -> str:
    """从字符串里取第一个 ASCII 字母（大写）。没有就返回空串。"""
    for ch in (s or ""):
        if ch.isascii() and ch.isalpha():
            return ch.upper()
    return ""


def _extract_initials(name: str, fallback: str = "") -> str:
    """
    从姓名提取「首字母」用于占位头像。

    设计要点：Render Linux 容器与 macOS 本地通常**没有 CJK 字体**，中文字符在
    DejaVu/Arial 字体下会渲染成 tofu 方块。因此对非 ASCII 姓名，优先用 fallback
    （通常是邮箱）的首个 ASCII 字母，确保占位头像始终可读。

      - 英文/拉丁名：取首字母（多词组合前两词的首字母大写，如 "Alice Wang" → "AW"）
      - 中文/其它非 ASCII：先尝试从邮箱取 ASCII 首字母；都没有再退回到名字首字
      - 都没有：返回 "?"
    """
    s = (name or "").strip()
    if s:
        first = s[0]
        if first.isascii() and first.isalpha():
            parts = [p for p in s.split() if p]
            if (
                len(parts) >= 2
                and parts[1]
                and parts[1][0].isascii()
                and parts[1][0].isalpha()
            ):
                return (first + parts[1][0]).upper()
            return first.upper()
        # 姓名非 ASCII：优先用邮箱里的 ASCII 首字母
        ascii_from_fallback = _first_ascii_letter(fallback)
        if ascii_from_fallback:
            return ascii_from_fallback
        # 实在没办法：返回原字符（极端兜底，知道会渲染成 tofu）
        return first

    ascii_from_fallback = _first_ascii_letter(fallback)
    if ascii_from_fallback:
        return ascii_from_fallback
    return "?"


@lru_cache(maxsize=1)
def _load_avatar_font():
    """加载一个适合 200×200 头像里写首字母的字体，找不到就返回 Pillow 默认字体。"""
    if ImageFont is None:
        return None
    for path in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, 90)
        except Exception:  # noqa: BLE001
            continue
    try:
        return ImageFont.load_default()
    except Exception:  # noqa: BLE001
        return None


def _hex_to_rgb(color: str) -> tuple:
    c = color.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=512)
def _initial_avatar_data_uri(initials: str, color: str) -> str:
    """
    生成 200×200 圆形 PNG（背景色填充圆形 + 透明角 + 白色首字母），返回
    ``data:image/png;base64,...``。

    用透明角而不是靠 CSS ``border-radius`` 把方形剪圆，这样在不支持 CSS3 的
    老 Outlook (Word 渲染引擎) 里也能正确显示成圆形头像。

    用 ``lru_cache`` 按 (initials, color) 缓存：一次 cron 跑里如果有相同首字母
    + 相同颜色的候选人（不太常见），第二次直接命中缓存。
    """
    if Image is None or ImageDraw is None:
        return _SVG_PLACEHOLDER
    try:
        size = 200
        bg = _hex_to_rgb(color)
        # RGBA 模式 + 默认全透明，再用 ellipse 画一个不透明圆形背景
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((0, 0, size, size), fill=bg + (255,))

        font = _load_avatar_font()
        text = initials or "?"
        if font is not None and hasattr(draw, "textbbox"):
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx = (size - tw) // 2 - bbox[0]
            ty = (size - th) // 2 - bbox[1]
        else:
            tw = th = 40
            tx = (size - tw) // 2
            ty = (size - th) // 2
        draw.text((tx, ty), text, fill=(255, 255, 255, 255), font=font)

        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except Exception:  # noqa: BLE001
        logger.exception("生成首字母头像 PNG 失败 initials=%s color=%s", initials, color)
        return _SVG_PLACEHOLDER


def _resolve_site_url() -> str:
    """返回前端站点根 URL（用于邮件 CTA 按钮）。"""
    candidates = [
        getattr(settings, "FRONTEND_URL", None),
        getattr(settings, "FRONTEND_BASE_URL", None),
        os.environ.get("FRONTEND_URL"),
        os.environ.get("FRONTEND_BASE_URL"),
    ]
    for c in candidates:
        if c:
            return str(c).rstrip("/")
    return "https://holymarriage.com"


def _resolve_backend_base_url() -> str:
    """返回后端公开访问根 URL（用于把相对的头像路径拼成绝对 URL）。"""
    backend = getattr(settings, "BACKEND_PUBLIC_URL", None)
    if backend:
        return str(backend).rstrip("/")
    hosted = os.environ.get("HOSTED_URL")
    if hosted:
        if not hosted.startswith(("http://", "https://")):
            hosted = f"https://{hosted}"
        return hosted.rstrip("/")
    return "http://localhost:8000"


def _absolute_avatar_url(client, display_name: Optional[str] = None) -> str:
    """安全地拿到候选人的绝对头像 URL（带隐私开关 + 首字母 PNG 占位符）。

    流程：
      1. 先用 :func:`get_visible_avatar_url` 拿真实头像（自动尊重 ``photos_public``）。
      2. 若得到相对路径，拼上 ``BACKEND_PUBLIC_URL`` / ``HOSTED_URL`` 兜底成绝对 URL。
      3. 真实头像缺失/不可用 → 现场生成一张「首字母 + 品牌色背景」的圆形 PNG，
         以 ``data:image/png;base64,...`` 内联，**所有邮件客户端都能渲染**，
         不依赖任何外部图床。
    """
    try:
        url = get_visible_avatar_url(client, viewer_is_staff=False)
    except Exception:  # noqa: BLE001
        url = None
    if url:
        parsed = urlparse(url)
        if parsed.scheme in ("http", "https"):
            return url
        base = _resolve_backend_base_url()
        if url.startswith("/"):
            return f"{base}{url}"
        return f"{base}/{url}"

    name = display_name or _display_name(client)
    initials = _extract_initials(name, fallback=client.email or "")
    color = _pick_avatar_color(name or initials)
    return _initial_avatar_data_uri(initials, color)


def _display_name(client) -> str:
    name = (client.get_full_name() or "").strip()
    if name:
        return name
    return client.email or "Holy Birds Marriage 会员"


def _build_match_entry(candidate, profiles_by_id) -> dict:
    """组装单个候选人在邮件里的展示数据。"""
    profile = profiles_by_id.get(candidate.id)
    detail_lines: List[str] = []
    detail_parts: List[str] = []
    if profile:
        if profile.age:
            detail_lines.append(f"年龄 Age: {profile.age}")
            detail_parts.append(f"{profile.age}岁")
        location_bits = [p for p in (profile.city, profile.country) if p]
        if location_bits:
            joined = " · ".join(location_bits)
            detail_lines.append(f"所在地 Location: {joined}")
            detail_parts.append(joined)
    display_name = _display_name(candidate)
    return {
        "id": str(candidate.id),
        "display_name": display_name,
        "avatar_url": _absolute_avatar_url(candidate, display_name=display_name),
        "detail_lines": detail_lines,
        "detail_text": " · ".join(detail_parts),
    }


def _chunk_rows(items: List[dict], cols: int = 2) -> List[List[dict]]:
    """把卡片切成每行 cols 个的二维数组，邮件模板里直接 for row in match_rows 用。"""
    return [items[i : i + cols] for i in range(0, len(items), cols)]


# ---------------------------------------------------------------- selection ---


def _eligible_recipients_qs():
    """符合「Silver/Gold + 活跃 + 已验证 + 未过期」的收件人查询集。"""
    now = timezone.now()
    return (
        Clients.objects.filter(
            membership_level__gte=2,
            status="active",
            email__isnull=False,
            is_verified=True,
        )
        .exclude(email="")
        .filter(
            Q(membership_expires_at__isnull=True) | Q(membership_expires_at__gt=now)
        )
        .order_by("created_at")
    )


def _eligible_candidate_ids():
    """活跃 + 填了自我问卷的客户 ID 集合（推荐池）。"""
    answered_ids = set(
        ClientAnswers.objects.filter(is_current=True)
        .values_list("client_id", flat=True)
        .distinct()
    )
    if not answered_ids:
        return set()
    active_ids = set(
        Clients.objects.filter(id__in=answered_ids, status="active").values_list(
            "id", flat=True
        )
    )
    return active_ids


def _find_perfect_matches(
    recipient,
    criteria_rows,
    candidate_pool: Iterable,
    limit: Optional[int] = None,
) -> List:
    """返回与 recipient 100% 匹配的候选人列表，最多 ``limit`` 个。"""
    candidates = [c for c in candidate_pool if c.id != recipient.id]
    if not candidates:
        return []
    question_ids = [row[4] for row in criteria_rows]
    candidate_ids = [c.id for c in candidates]
    answers_by_client = _fetch_candidate_answers_map(candidate_ids, question_ids)

    matches = []
    for c in candidates:
        ans_map = answers_by_client.get(c.id) or {}
        if _compute_match_score(criteria_rows, ans_map) == 100:
            matches.append(c)
            if limit and len(matches) >= limit:
                break
    return matches


# -------------------------------------------------------------------- send ---


def _render_email(recipient, recipient_name, matches, site_url):
    """渲染 HTML + 纯文本邮件正文，返回 (subject, text_body, html_body)。"""
    profiles_by_id = {}
    if matches:
        profile_qs = ClientProfiles.objects.filter(
            client_id__in=[m.id for m in matches]
        )
        profiles_by_id = {p.pk: p for p in profile_qs}

    match_entries = [_build_match_entry(m, profiles_by_id) for m in matches]
    membership_label = _MEMBERSHIP_LABELS.get(recipient.membership_level or 0, "")

    context = {
        "recipient_name": recipient_name,
        "matches": match_entries,
        "match_rows": _chunk_rows(match_entries, cols=2),
        "site_url": site_url,
        "membership_label": membership_label,
    }

    today = timezone.localdate()
    if matches:
        subject = (
            f"今日为您匹配 {len(matches)} 位 100% 契合的会员 "
            f"/ {len(matches)} perfect match{'es' if len(matches) > 1 else ''} for you"
        )
    else:
        subject = (
            f"今日推荐 {today:%m-%d} / Daily Match Update"
        )

    html_body = render_to_string("client/email/daily_recommendation.html", context)
    text_body = render_to_string("client/email/daily_recommendation.txt", context)
    return subject, text_body, html_body


# ------------------------------------------------------------------ command ---


class Command(BaseCommand):
    help = "每日给 Silver/Gold 会员发送 100% 匹配的客户推荐邮件"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="只打印将要发送的对象与匹配数量，不实际发邮件",
        )
        parser.add_argument(
            "--email",
            type=str,
            default=None,
            help="把所有邮件都改发到这个邮箱（调试用，覆盖真实收件人）",
        )
        parser.add_argument(
            "--max-per-run",
            type=int,
            default=None,
            help="本次最多处理的收件人数量",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=6,
            help="每封邮件最多展示的匹配候选人数（默认 6）",
        )

    def handle(self, *args, **options):
        dry_run: bool = options["dry_run"]
        override_email: Optional[str] = options.get("email")
        max_per_run: Optional[int] = options.get("max_per_run")
        per_email_limit: int = options["limit"]

        site_url = _resolve_site_url()

        recipients_qs = _eligible_recipients_qs()
        if max_per_run:
            recipients_qs = recipients_qs[:max_per_run]
        recipients = list(recipients_qs)
        self.stdout.write(
            self.style.NOTICE(
                f"[daily_emails] 候选收件人（Silver/Gold + active + verified + 未过期）：{len(recipients)}"
            )
        )
        if not recipients:
            self.stdout.write(self.style.WARNING("没有符合条件的收件人，结束。"))
            return

        # 候选人池：一次性查出来，所有收件人共享，避免每个收件人都做一遍全表扫描
        candidate_ids = _eligible_candidate_ids()
        if not candidate_ids:
            self.stdout.write(self.style.WARNING("候选人池为空（没人填过问卷），结束。"))
            return
        candidate_pool = list(
            Clients.objects.filter(id__in=candidate_ids)
            .select_related("avatar")
            .order_by("created_at")
        )
        self.stdout.write(
            self.style.NOTICE(f"[daily_emails] 候选人池规模：{len(candidate_pool)}")
        )

        sender = getattr(settings, "DEFAULT_FROM_EMAIL", None)
        if not sender and not dry_run:
            self.stdout.write(
                self.style.ERROR("DEFAULT_FROM_EMAIL 未配置，无法发送邮件。")
            )
            return

        sent = 0
        skipped_no_questionnaire = 0
        empty_match = 0
        failed = 0

        connection = None if dry_run else mail.get_connection()
        try:
            if connection:
                connection.open()
            for recipient in recipients:
                recipient_label = recipient.email or str(recipient.id)
                criteria_rows = _load_criteria_rows(recipient)
                if not criteria_rows:
                    skipped_no_questionnaire += 1
                    self.stdout.write(
                        f"  · 跳过 {recipient_label}：未填写期望问卷"
                    )
                    continue

                matches = _find_perfect_matches(
                    recipient,
                    criteria_rows,
                    candidate_pool,
                    limit=per_email_limit,
                )
                if not matches:
                    empty_match += 1

                recipient_name = _display_name(recipient)
                subject, text_body, html_body = _render_email(
                    recipient, recipient_name, matches, site_url
                )

                actual_to = override_email or recipient.email
                if dry_run:
                    self.stdout.write(
                        f"  · [DRY] {recipient_label} → {actual_to}："
                        f"匹配 {len(matches)} 人"
                    )
                    continue

                try:
                    msg = EmailMultiAlternatives(
                        subject=subject,
                        body=text_body,
                        from_email=sender,
                        to=[actual_to],
                        connection=connection,
                    )
                    msg.attach_alternative(html_body, "text/html")
                    msg.send()
                    sent += 1
                    self.stdout.write(
                        f"  · 已发送 {actual_to}（匹配 {len(matches)} 人）"
                    )
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    logger.exception(
                        "每日推荐邮件发送失败 - 收件人: %s, 错误: %s",
                        actual_to, exc,
                    )
                    self.stdout.write(
                        self.style.ERROR(f"  ! 失败 {actual_to}：{exc}")
                    )
        finally:
            if connection:
                try:
                    connection.close()
                except Exception:  # noqa: BLE001
                    pass

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=" * 60))
        self.stdout.write(self.style.SUCCESS("每日推荐邮件汇总"))
        self.stdout.write(self.style.SUCCESS(f"  收件人总数:        {len(recipients)}"))
        self.stdout.write(self.style.SUCCESS(f"  实际发送成功:      {sent}"))
        self.stdout.write(self.style.SUCCESS(f"  跳过（未填问卷）:  {skipped_no_questionnaire}"))
        self.stdout.write(self.style.SUCCESS(f"  发送但无匹配:      {empty_match}"))
        self.stdout.write(self.style.SUCCESS(f"  失败:              {failed}"))
        if dry_run:
            self.stdout.write(self.style.WARNING("  模式:             DRY-RUN（未实际发邮件）"))
        self.stdout.write(self.style.SUCCESS("=" * 60))

        logger.info(
            "每日推荐邮件完成 - 收件人: %s, 成功: %s, 失败: %s, 未填问卷跳过: %s, 无匹配: %s",
            len(recipients), sent, failed, skipped_no_questionnaire, empty_match,
        )
