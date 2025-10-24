#!/usr/bin/env python
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from wagtail.images.models import Image
from holy_marriage_backend.pages.models import ActivityPage

print("检查数据库中的图片记录:")
try:
    count = Image.objects.count()
    print(f"总共有 {count} 个图片记录")
except Exception as e:
    print(f"查询图片记录时出错: {e}")

print(f"\n检查ActivityPage记录:")
print(f"总共有 {ActivityPage.objects.count()} 个ActivityPage记录")

for page in ActivityPage.objects.all():
    print(f"- ID: {page.id}, Title: {page.title}, Cover Image ID: {page.cover_image_id}")

# 检查是否有孤立的cover_image_id引用
print(f"\n检查孤立的cover_image_id引用:")
for page in ActivityPage.objects.all():
    if page.cover_image_id:
        try:
            img = Image.objects.get(id=page.cover_image_id)
            print(f"ActivityPage {page.id} 的 cover_image_id {page.cover_image_id} 存在")
        except Image.DoesNotExist:
            print(f"⚠️  ActivityPage {page.id} 的 cover_image_id {page.cover_image_id} 不存在！")
