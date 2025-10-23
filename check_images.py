#!/usr/bin/env python
"""
检查图片存储和URL生成问题
"""
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from holy_marriage_backend.images.models import CustomImage
from django.conf import settings
import requests

def check_images():
    print('🔍 检查图片存储配置...')
    print(f'STORAGES配置: {settings.STORAGES}')
    print(f'MEDIA_URL: {settings.MEDIA_URL}')
    print()

    print('🔍 检查数据库中的图片...')
    images = CustomImage.objects.all()
    print(f'图片总数: {images.count()}')

    for img in images[:3]:  # 只显示前3个
        print(f'ID: {img.id}, Title: {img.title}')
        print(f'File name: {img.file.name}')
        print(f'File URL: {img.file.url}')
        print(f'File size: {img.file.size if img.file else "N/A"}')
        
        # 测试URL是否可访问
        try:
            response = requests.head(img.file.url, timeout=5)
            print(f'URL状态: {response.status_code}')
        except Exception as e:
            print(f'URL访问错误: {e}')
        print('---')

    print('🔍 检查存储后端...')
    from django.core.files.storage import default_storage
    print(f'默认存储后端: {type(default_storage).__name__}')
    print(f'存储后端配置: {default_storage.__dict__}')

if __name__ == "__main__":
    check_images()
