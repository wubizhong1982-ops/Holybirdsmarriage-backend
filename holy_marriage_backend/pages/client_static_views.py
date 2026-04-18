"""客户端静态内容：喜结良缘榜 API 与管理页"""
from __future__ import annotations

import json
import uuid
from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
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

from .client_static_models import ClientSuccessStoriesMeta, ClientSuccessStoryItem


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
