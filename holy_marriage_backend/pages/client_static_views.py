"""客户端静态内容：喜结良缘榜 API 与管理页"""
from __future__ import annotations

import json
import uuid
from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from datetime import date

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import RedirectView, TemplateView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .client_static_models import (
    ClientAboutPage,
    ClientLegalDocument,
    ClientSuccessStoriesMeta,
    ClientSuccessStoryItem,
)


def get_success_stories_payload() -> dict[str, Any]:
    """组装与前端约定的 JSON 结构。"""
    meta_row = ClientSuccessStoriesMeta.objects.filter(id=1).first()
    if meta_row is None:
        meta = {
            "title_zh": "",
            "title_en": "",
            "reviews_from_zh": "",
            "reviews_from_en": "",
            "couples_count_label_zh": "",
            "couples_count_label_en": "",
            "couples_count": 0,
        }
    else:
        meta = {
            "title_zh": meta_row.title_zh or "",
            "title_en": meta_row.title_en or "",
            "reviews_from_zh": meta_row.reviews_from_zh or "",
            "reviews_from_en": meta_row.reviews_from_en or "",
            "couples_count_label_zh": meta_row.couples_count_label_zh or "",
            "couples_count_label_en": meta_row.couples_count_label_en or "",
            "couples_count": meta_row.couples_count or 0,
        }

    items = ClientSuccessStoryItem.objects.all().order_by("sort_order", "id")
    stories = []
    for row in items:
        stories.append(
            {
                "id": str(row.id),
                "sort_order": row.sort_order,
                "image_url": row.image_url or "",
                "names_zh": row.names_zh or "",
                "names_en": row.names_en or "",
                "story_zh": row.story_zh or "",
                "story_en": row.story_en or "",
            }
        )

    return {**meta, "stories": stories}


class SuccessStoriesPublicAPIView(APIView):
    """GET /api/pages/success-stories/ — 无需登录"""

    permission_classes = [AllowAny]

    def get(self, request):
        data = get_success_stories_payload()
        return Response(data)


class ClientStaticHubView(LoginRequiredMixin, TemplateView):
    """客户端静态内容控制台首页（模块入口）"""

    template_name = "pages/client_static_hub.html"


class RedirectLegacySuccessStoriesAdminView(RedirectView):
    """旧地址 /client-static/success-stories/ 跳转到编辑页"""

    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        return reverse("pages:client_static_success_stories_edit")


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ClientStaticSuccessStoriesEditView(LoginRequiredMixin, View):
    """喜结良缘榜编辑页（GET 表单 + POST JSON 保存）"""

    def get(self, request):
        try:
            initial = get_success_stories_payload()
        except Exception:
            initial = {
                "title_zh": "",
                "title_en": "",
                "reviews_from_zh": "",
                "reviews_from_en": "",
                "couples_count_label_zh": "",
                "couples_count_label_en": "",
                "couples_count": 0,
                "stories": [],
            }
        return render(
            request,
            "pages/client_static_success_stories.html",
            {
                "initial_json": json.dumps(initial, ensure_ascii=False),
            },
        )

    def post(self, request):
        try:
            body = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"success": False, "error": "无效 JSON"}, status=400)

        meta_in = body.get("meta") or {}
        stories_in = body.get("stories")
        if not isinstance(meta_in, dict):
            return JsonResponse({"success": False, "error": "meta 须为对象"}, status=400)
        if not isinstance(stories_in, list):
            return JsonResponse({"success": False, "error": "stories 须为数组"}, status=400)

        now = timezone.now()
        try:
            couples_count = int(meta_in.get("couples_count", 0))
        except (TypeError, ValueError):
            couples_count = 0

        meta_fields = {
            "title_zh": str(meta_in.get("title_zh") or ""),
            "title_en": str(meta_in.get("title_en") or ""),
            "reviews_from_zh": str(meta_in.get("reviews_from_zh") or ""),
            "reviews_from_en": str(meta_in.get("reviews_from_en") or ""),
            "couples_count_label_zh": str(meta_in.get("couples_count_label_zh") or ""),
            "couples_count_label_en": str(meta_in.get("couples_count_label_en") or ""),
            "couples_count": couples_count,
            "updated_at": now,
        }

        cleaned_stories: list[dict[str, Any]] = []
        for idx, raw in enumerate(stories_in):
            if not isinstance(raw, dict):
                continue
            cleaned_stories.append(
                {
                    "sort_order": idx,
                    "image_url": str(raw.get("image_url") or ""),
                    "names_zh": str(raw.get("names_zh") or ""),
                    "names_en": str(raw.get("names_en") or ""),
                    "story_zh": str(raw.get("story_zh") or ""),
                    "story_en": str(raw.get("story_en") or ""),
                }
            )

        try:
            with transaction.atomic():
                ClientSuccessStoriesMeta.objects.update_or_create(
                    id=1,
                    defaults=meta_fields,
                )
                ClientSuccessStoryItem.objects.all().delete()
                for s in cleaned_stories:
                    ClientSuccessStoryItem.objects.create(
                        id=uuid.uuid4(),
                        sort_order=s["sort_order"],
                        image_url=s["image_url"],
                        names_zh=s["names_zh"],
                        names_en=s["names_en"],
                        story_zh=s["story_zh"],
                        story_en=s["story_en"],
                        created_at=now,
                        updated_at=now,
                    )
        except Exception as exc:
            return JsonResponse({"success": False, "error": str(exc)}, status=500)

        return JsonResponse({"success": True, "data": get_success_stories_payload()})


# -----------------------------------------------------------------------------
# 关于我们 — GET /api/pages/about/
# -----------------------------------------------------------------------------


def _as_str_list(val: Any) -> list[str]:
    if not isinstance(val, list):
        return []
    out: list[str] = []
    for x in val:
        if x is None:
            out.append("")
        else:
            out.append(str(x))
    return out


def _normalize_advantages(raw: Any) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        return []
    out: list[dict[str, str]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        out.append(
            {
                "title_zh": str(item.get("title_zh") or ""),
                "title_en": str(item.get("title_en") or ""),
                "body_zh": str(item.get("body_zh") or ""),
                "body_en": str(item.get("body_en") or ""),
            }
        )
    return out


def get_about_payload() -> dict[str, Any]:
    """与前端 AboutPagePayload / GET /api/pages/about/ 一致。"""
    row = ClientAboutPage.objects.filter(id=1).first()
    if row is None:
        return {
            "hero_tagline_zh": "",
            "hero_tagline_en": "",
            "overview_paragraphs_zh": [],
            "overview_paragraphs_en": [],
            "mission_zh": "",
            "mission_en": "",
            "advantages": [],
            "vision_zh": "",
            "vision_en": "",
            "closing_lines_zh": [],
            "closing_lines_en": [],
            "signature_zh": "",
            "signature_en": "",
        }

    adv_raw = row.advantages
    advantages = _normalize_advantages(adv_raw) if adv_raw is not None else []

    return {
        "hero_tagline_zh": row.hero_tagline_zh or "",
        "hero_tagline_en": row.hero_tagline_en or "",
        "overview_paragraphs_zh": _as_str_list(row.overview_paragraphs_zh),
        "overview_paragraphs_en": _as_str_list(row.overview_paragraphs_en),
        "mission_zh": row.mission_zh or "",
        "mission_en": row.mission_en or "",
        "advantages": advantages,
        "vision_zh": row.vision_zh or "",
        "vision_en": row.vision_en or "",
        "closing_lines_zh": _as_str_list(row.closing_lines_zh),
        "closing_lines_en": _as_str_list(row.closing_lines_en),
        "signature_zh": row.signature_zh or "",
        "signature_en": row.signature_en or "",
    }


class AboutPublicAPIView(APIView):
    """GET /api/pages/about/ — 无需登录"""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(get_about_payload())


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ClientStaticAboutEditView(LoginRequiredMixin, View):
    """关于我们编辑页（GET 表单 + POST JSON 保存）"""

    def get(self, request):
        try:
            initial = get_about_payload()
        except Exception:
            initial = {
                "hero_tagline_zh": "",
                "hero_tagline_en": "",
                "overview_paragraphs_zh": [],
                "overview_paragraphs_en": [],
                "mission_zh": "",
                "mission_en": "",
                "advantages": [],
                "vision_zh": "",
                "vision_en": "",
                "closing_lines_zh": [],
                "closing_lines_en": [],
                "signature_zh": "",
                "signature_en": "",
            }
        return render(
            request,
            "pages/client_static_about.html",
            {"initial_json": json.dumps(initial, ensure_ascii=False)},
        )

    def post(self, request):
        try:
            body = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"success": False, "error": "无效 JSON"}, status=400)

        if not isinstance(body, dict):
            return JsonResponse({"success": False, "error": "请求体须为 JSON 对象"}, status=400)

        now = timezone.now()

        overview_zh = body.get("overview_paragraphs_zh")
        overview_en = body.get("overview_paragraphs_en")
        closing_zh = body.get("closing_lines_zh")
        closing_en = body.get("closing_lines_en")

        fields = {
            "hero_tagline_zh": str(body.get("hero_tagline_zh") or ""),
            "hero_tagline_en": str(body.get("hero_tagline_en") or ""),
            "overview_paragraphs_zh": (
                _as_str_list(overview_zh)
                if isinstance(overview_zh, list)
                else []
            ),
            "overview_paragraphs_en": (
                _as_str_list(overview_en)
                if isinstance(overview_en, list)
                else []
            ),
            "mission_zh": str(body.get("mission_zh") or ""),
            "mission_en": str(body.get("mission_en") or ""),
            "advantages": _normalize_advantages(body.get("advantages")),
            "vision_zh": str(body.get("vision_zh") or ""),
            "vision_en": str(body.get("vision_en") or ""),
            "closing_lines_zh": (
                _as_str_list(closing_zh) if isinstance(closing_zh, list) else []
            ),
            "closing_lines_en": (
                _as_str_list(closing_en) if isinstance(closing_en, list) else []
            ),
            "signature_zh": str(body.get("signature_zh") or ""),
            "signature_en": str(body.get("signature_en") or ""),
            "updated_at": now,
        }

        try:
            with transaction.atomic():
                ClientAboutPage.objects.update_or_create(id=1, defaults=fields)
        except Exception as exc:
            return JsonResponse({"success": False, "error": str(exc)}, status=500)

        return JsonResponse({"success": True, "data": get_about_payload()})


# -----------------------------------------------------------------------------
# 用户协议与隐私政策 — GET /api/pages/legal/
# -----------------------------------------------------------------------------


def _format_optional_date(d: date | None) -> str | None:
    if d is None:
        return None
    return d.isoformat()


def _legal_doc_payload(
    row: ClientLegalDocument | None,
    *,
    include_last_updated: bool,
) -> dict[str, Any]:
    if row is None:
        base: dict[str, Any] = {
            "title_zh": "",
            "title_en": "",
            "body_zh": "",
            "body_en": "",
            "effective_date": None,
        }
        if include_last_updated:
            base["last_updated_date"] = None
        return base
    out: dict[str, Any] = {
        "title_zh": row.title_zh or "",
        "title_en": row.title_en or "",
        "body_zh": row.body_zh or "",
        "body_en": row.body_en or "",
        "effective_date": _format_optional_date(row.effective_date),
    }
    if include_last_updated:
        out["last_updated_date"] = _format_optional_date(row.last_updated_date)
    return out


def get_legal_payload() -> dict[str, Any]:
    """与前端 RegisterLegalModal / GET /api/pages/legal/ 一致。"""
    ua = ClientLegalDocument.objects.filter(id=1).first()
    pp = ClientLegalDocument.objects.filter(id=2).first()
    return {
        "userAgreement": _legal_doc_payload(ua, include_last_updated=False),
        "privacyPolicy": _legal_doc_payload(pp, include_last_updated=True),
    }


def _parse_optional_date(val: Any) -> date | None:
    if val is None or val == "":
        return None
    if isinstance(val, date):
        return val
    s = str(val).strip()
    if not s:
        return None
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None


class LegalPublicAPIView(APIView):
    """GET /api/pages/legal/ — 无需登录；一次返回用户协议与隐私政策全文"""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(get_legal_payload())


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ClientStaticLegalEditView(LoginRequiredMixin, View):
    """用户协议与隐私政策编辑页（GET 表单 + POST JSON 保存）"""

    def get(self, request):
        try:
            initial = get_legal_payload()
        except Exception:
            initial = {
                "userAgreement": _legal_doc_payload(None, include_last_updated=False),
                "privacyPolicy": _legal_doc_payload(None, include_last_updated=True),
            }
        return render(
            request,
            "pages/client_static_legal.html",
            {"initial_json": json.dumps(initial, ensure_ascii=False)},
        )

    def post(self, request):
        try:
            body = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"success": False, "error": "无效 JSON"}, status=400)

        if not isinstance(body, dict):
            return JsonResponse({"success": False, "error": "请求体须为 JSON 对象"}, status=400)

        ua_in = body.get("userAgreement")
        pp_in = body.get("privacyPolicy")
        if not isinstance(ua_in, dict):
            return JsonResponse({"success": False, "error": "userAgreement 须为对象"}, status=400)
        if not isinstance(pp_in, dict):
            return JsonResponse({"success": False, "error": "privacyPolicy 须为对象"}, status=400)

        now = timezone.now()

        ua_fields = {
            "title_zh": str(ua_in.get("title_zh") or ""),
            "title_en": str(ua_in.get("title_en") or ""),
            "body_zh": str(ua_in.get("body_zh") or ""),
            "body_en": str(ua_in.get("body_en") or ""),
            "effective_date": _parse_optional_date(ua_in.get("effective_date")),
            "last_updated_date": None,
            "updated_at": now,
        }

        pp_fields = {
            "title_zh": str(pp_in.get("title_zh") or ""),
            "title_en": str(pp_in.get("title_en") or ""),
            "body_zh": str(pp_in.get("body_zh") or ""),
            "body_en": str(pp_in.get("body_en") or ""),
            "effective_date": _parse_optional_date(pp_in.get("effective_date")),
            "last_updated_date": _parse_optional_date(pp_in.get("last_updated_date")),
            "updated_at": now,
        }

        try:
            with transaction.atomic():
                ClientLegalDocument.objects.update_or_create(id=1, defaults=ua_fields)
                ClientLegalDocument.objects.update_or_create(id=2, defaults=pp_fields)
        except Exception as exc:
            return JsonResponse({"success": False, "error": str(exc)}, status=500)

        return JsonResponse({"success": True, "data": get_legal_payload()})
