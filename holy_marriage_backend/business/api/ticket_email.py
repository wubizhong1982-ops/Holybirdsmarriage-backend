"""活动门票确认邮件。

在客户成功购买活动门票后，调用 :func:`send_ticket_email` 异步发送一封包含
票据核验链接的邮件给买家。SMTP 实际发送走 ``send_email_async``，不阻塞主请求。

幂等性：调用方需自行根据 ``ClientActivityPurchase.ticket_email_sent_at`` 字段
做去重，避免重复发送。
"""
from __future__ import annotations

import logging
import os
from decimal import Decimal
from typing import Optional

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import formats

from holy_marriage_backend.utils.email import send_email_async

logger = logging.getLogger(__name__)


def _resolve_backend_base_url() -> str:
    """返回后端公开访问 URL（用于拼装票据核验链接）。

    优先级：``settings.BACKEND_PUBLIC_URL`` > ``HOSTED_URL`` 环境变量 > ``http://localhost:8000``。
    """
    backend = getattr(settings, "BACKEND_PUBLIC_URL", None)
    if backend:
        return str(backend).rstrip("/")

    hosted = os.environ.get("HOSTED_URL")
    if hosted:
        if not hosted.startswith(("http://", "https://")):
            hosted = f"https://{hosted}"
        return hosted.rstrip("/")

    return "http://localhost:8000"


def _format_amount(amount, currency: str) -> Optional[str]:
    """将金额格式化为「12.00 USD」之类的展示字符串。"""
    if amount is None:
        return None
    try:
        value = amount if isinstance(amount, Decimal) else Decimal(str(amount))
    except Exception:  # noqa: BLE001
        return None
    quantized = value.quantize(Decimal("0.01"))
    code = (currency or "").upper() or "USD"
    return f"{quantized} {code}"


def _format_activity_datetime(activity_page) -> Optional[str]:
    """根据 ActivityPage 的 start/end 时间组合一个易读字符串。"""
    start = getattr(activity_page, "start_date", None)
    end = getattr(activity_page, "end_date", None)
    if not start and not end:
        return None

    def _fmt(dt):
        if not dt:
            return ""
        try:
            return formats.date_format(dt, "DATETIME_FORMAT", use_l10n=True)
        except Exception:  # noqa: BLE001
            return dt.strftime("%Y-%m-%d %H:%M")

    if start and end:
        return f"{_fmt(start)} ~ {_fmt(end)}"
    return _fmt(start or end)


def build_ticket_email_context(purchase, activity_page) -> dict:
    """构造模板上下文。"""
    client = purchase.client
    buyer_name = (
        client.get_full_name()
        if hasattr(client, "get_full_name")
        else f"{getattr(client, 'first_name', '') or ''} {getattr(client, 'last_name', '') or ''}".strip()
    )
    buyer_name = buyer_name or client.email or "用户"

    verify_url = f"{_resolve_backend_base_url()}/ticket/{purchase.ticket_token}/"

    return {
        "buyer_name": buyer_name,
        "activity_title": getattr(activity_page, "title", "") or purchase.activity_id,
        "activity_title_en": (getattr(activity_page, "title_en", "") or "").strip(),
        "activity_datetime": _format_activity_datetime(activity_page),
        "activity_location": (getattr(activity_page, "location", "") or "").strip() or None,
        "amount_display": _format_amount(purchase.amount, purchase.currency),
        "verify_url": verify_url,
    }


def send_ticket_email(purchase, activity_page) -> None:
    """异步发送购票确认邮件。

    任何异常都会被吞掉并记日志，避免影响支付成功响应。
    """
    try:
        recipient = getattr(purchase.client, "email", None)
        if not recipient:
            logger.warning(
                "购票确认邮件未发送：客户无邮箱 purchase_id=%s", purchase.pk
            )
            return

        context = build_ticket_email_context(purchase, activity_page)

        html_body = render_to_string("client/email/ticket_email.html", context)
        text_body = render_to_string("client/email/ticket_email.txt", context)

        title = context["activity_title"]
        subject = f"购票成功 / Your ticket is confirmed — {title}"

        send_email_async(
            subject=subject,
            recipient=recipient,
            body_text=text_body,
            body_html=html_body,
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
        )
        logger.info(
            "购票确认邮件已加入异步发送队列: %s purchase=%s",
            recipient, purchase.pk,
        )
    except Exception:  # noqa: BLE001
        logger.exception("购票确认邮件构造失败 purchase=%s", getattr(purchase, "pk", None))
