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
