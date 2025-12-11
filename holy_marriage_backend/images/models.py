from django.db import models
from wagtail.images.models import Image, AbstractImage, AbstractRendition
from wagtail.images.models import WagtailImageField
import os
from datetime import datetime


def smart_upload_to(instance, filename):
    """
    根据 collection 自动选择上传路径
    - Client Images collection: clientsImages/original_images/YYYY/MM/DD/filename
    - 其他 collection: images/original_images/YYYY/MM/DD/filename
    """
    # 获取当前日期用于组织文件夹
    now = datetime.now()
    date_path = now.strftime('%Y/%m/%d')
    
    # 生成唯一文件名（添加时间戳避免冲突）
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{now.strftime('%Y%m%d_%H%M%S')}{ext}"
    
    # 根据 collection 判断路径
    base_path = "images/original_images"  # 默认 CMS 路径
    
    if instance.collection:
        collection_name = instance.collection.name.lower()
        # 如果 collection 名称包含 client 相关关键词，使用客户端路径
        if any(keyword in collection_name for keyword in ['client', 'user', 'avatar', 'selfie']):
            base_path = "clientsImages/original_images"
    
    return f"{base_path}/{date_path}/{unique_filename}"


def smart_rendition_upload_to(instance, filename):
    """
    为 rendition 生成上传路径
    - Client Images collection: clientsImages/images/YYYY/MM/DD/filename
    - 其他 collection: images/images/YYYY/MM/DD/filename
    """
    now = datetime.now()
    date_path = now.strftime('%Y/%m/%d')
    
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{now.strftime('%Y%m%d_%H%M%S')}{ext}"
    
    # 根据父图片的 collection 判断路径
    base_path = "images/images"  # 默认 CMS 路径
    
    if instance.image and instance.image.collection:
        collection_name = instance.image.collection.name.lower()
        if any(keyword in collection_name for keyword in ['client', 'user', 'avatar', 'selfie']):
            base_path = "clientsImages/images"
    
    return f"{base_path}/{date_path}/{unique_filename}"


class CustomImage(AbstractImage):
    """
    自定义图片模型，使用R2存储
    支持基于 Collection 的路径分割
    """
    # 重写 file 字段，使用自定义的 upload_to 函数
    file = WagtailImageField(
        verbose_name='file',
        upload_to=smart_upload_to,
        width_field='width',
        height_field='height'
    )
    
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
    支持基于 Collection 的路径分割
    """
    image = models.ForeignKey(
        CustomImage,
        on_delete=models.CASCADE,
        related_name='renditions'
    )
    
    # 重写 file 字段，使用自定义的 upload_to 函数
    file = WagtailImageField(
        verbose_name='file',
        upload_to=smart_rendition_upload_to,
        width_field='width',
        height_field='height'
    )

    class Meta:
        unique_together = (
            ('image', 'filter_spec', 'focal_point_key'),
        )
        verbose_name = "图片渲染"
        verbose_name_plural = "图片渲染"
