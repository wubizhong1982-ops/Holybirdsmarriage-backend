"""客户端静态内容表（由 SQL 维护，managed=False）"""
import uuid

from django.db import models


class ClientSuccessStoriesMeta(models.Model):
    """喜结良缘榜：区块标题、统计文案与数字（固定 id=1）"""

    id = models.SmallIntegerField(primary_key=True)
    title_zh = models.TextField()
    title_en = models.TextField()
    reviews_from_zh = models.TextField()
    reviews_from_en = models.TextField()
    couples_count_label_zh = models.TextField()
    couples_count_label_en = models.TextField()
    couples_count = models.IntegerField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "client_success_stories_meta"


class ClientAboutPage(models.Model):
    """关于我们：Hero 金句、概况段落、使命、优势列表、愿景、收尾（固定 id=1）"""

    id = models.SmallIntegerField(primary_key=True)
    hero_tagline_zh = models.TextField()
    hero_tagline_en = models.TextField()
    overview_paragraphs_zh = models.JSONField(default=list)
    overview_paragraphs_en = models.JSONField(default=list)
    mission_zh = models.TextField()
    mission_en = models.TextField()
    advantages = models.JSONField(default=list)
    vision_zh = models.TextField()
    vision_en = models.TextField()
    closing_lines_zh = models.JSONField(default=list)
    closing_lines_en = models.JSONField(default=list)
    signature_zh = models.TextField()
    signature_en = models.TextField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "client_about_page"


class ClientLegalDocument(models.Model):
    """用户协议（id=1）与隐私政策（id=2），注册页与 GET /api/pages/legal/"""

    id = models.SmallIntegerField(primary_key=True)
    title_zh = models.TextField()
    title_en = models.TextField()
    body_zh = models.TextField()
    body_en = models.TextField()
    effective_date = models.DateField(null=True, blank=True)
    last_updated_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "client_legal_documents"


class ClientSuccessStoryItem(models.Model):
    """喜结良缘榜：单条故事（图片 URL + 中英姓名与正文）"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sort_order = models.IntegerField()
    image_url = models.TextField()
    names_zh = models.TextField()
    names_en = models.TextField()
    story_zh = models.TextField()
    story_en = models.TextField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "client_success_story_items"
        ordering = ["sort_order", "id"]
