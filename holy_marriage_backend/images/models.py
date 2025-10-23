from django.db import models
from wagtail.images.models import Image, AbstractImage, AbstractRendition


class CustomImage(AbstractImage):
    """
    自定义图片模型，使用R2存储
    """
    # 可以在这里添加自定义字段
    alt_text = models.CharField(
        max_length=255,
        blank=True,
        help_text="图片的替代文本，用于无障碍访问"
    )
    
    # Wagtail需要的admin_form_fields
    admin_form_fields = (
        'title',
        'file',
        'collection',
        'tags',
        'alt_text',
    )
    
    class Meta:
        verbose_name = "图片"
        verbose_name_plural = "图片"


class CustomRendition(AbstractRendition):
    """
    自定义图片渲染模型，使用R2存储
    """
    image = models.ForeignKey(
        CustomImage,
        on_delete=models.CASCADE,
        related_name='renditions'
    )

    class Meta:
        unique_together = (
            ('image', 'filter_spec', 'focal_point_key'),
        )
        verbose_name = "图片渲染"
        verbose_name_plural = "图片渲染"
