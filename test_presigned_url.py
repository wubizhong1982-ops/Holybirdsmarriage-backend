#!/usr/bin/env python
"""
测试预签名URL生成
"""
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from holy_marriage_backend.images.models import CustomImage
from django.core.files.storage import default_storage
import requests

def test_presigned_url():
    print('🔍 测试预签名URL生成...')
    
    # 获取图片
    image = CustomImage.objects.first()
    if not image:
        print('❌ 没有找到图片')
        return
    
    print(f'图片: {image.title}')
    print(f'文件路径: {image.file.name}')
    
    # 获取URL
    url = image.file.url
    print(f'生成的URL: {url}')
    
    # 检查URL是否包含查询参数
    if '?' in url:
        print('✅ URL包含查询参数（预签名URL）')
    else:
        print('❌ URL不包含查询参数')
    
    # 测试URL访问
    try:
        response = requests.head(url, timeout=10)
        print(f'URL状态码: {response.status_code}')
        if response.status_code == 200:
            print('✅ URL可以正常访问')
        else:
            print(f'❌ URL访问失败: {response.status_code}')
    except Exception as e:
        print(f'❌ URL访问错误: {e}')
    
    # 测试直接生成预签名URL
    print('\n🔍 测试直接生成预签名URL...')
    try:
        presigned_url = default_storage.url(image.file.name)
        print(f'预签名URL: {presigned_url}')
        
        response = requests.head(presigned_url, timeout=10)
        print(f'预签名URL状态码: {response.status_code}')
        if response.status_code == 200:
            print('✅ 预签名URL可以正常访问')
        else:
            print(f'❌ 预签名URL访问失败: {response.status_code}')
    except Exception as e:
        print(f'❌ 预签名URL生成错误: {e}')

if __name__ == "__main__":
    test_presigned_url()
