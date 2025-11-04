#!/usr/bin/env python
"""
上传测试图片到 R2 的 Client Images collection
"""
import os
import sys
import django
from pathlib import Path

# 设置 Django 环境
BASE_DIR = Path(__file__).resolve(strict=True).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.core.files import File
from wagtail.models import Collection
from holy_marriage_backend.images.models import CustomImage

def upload_test_image():
    """上传 test.jpg 到 Client Images collection"""
    # 图片文件路径
    image_path = BASE_DIR / 'holy_marriage_backend' / 'images' / 'test.jpg'
    
    if not image_path.exists():
        print(f"❌ 错误：找不到文件 {image_path}")
        return False
    
    # 获取或创建 Client Images collection
    try:
        client_collection = Collection.objects.get(name='Client Images')
        print(f"✅ 找到 Client Images collection: ID={client_collection.id}, Path={client_collection.path}")
    except Collection.DoesNotExist:
        print("❌ 错误：找不到 Client Images collection")
        print("   请先运行 SQL 脚本创建 Client Images collection")
        return False
    
    # 创建 CustomImage 实例
    try:
        with open(image_path, 'rb') as f:
            image_file = File(f, name='test.jpg')
            
            image = CustomImage.objects.create(
                title='Test Image for Client Images',
                file=image_file,
                collection=client_collection,
                alt_text='Test image uploaded to Client Images collection'
            )
            
            print(f"✅ 图片上传成功！")
            print(f"   - Image ID: {image.id}")
            print(f"   - Title: {image.title}")
            print(f"   - Collection: {image.collection.name}")
            print(f"   - File URL: {image.file.url}")
            print(f"   - File Path: {image.file.name}")
            print(f"   - 文件应该上传到: clientsImages/original_images/...")
            
            return True
    except Exception as e:
        print(f"❌ 上传失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("上传测试图片到 R2 Client Images collection")
    print("=" * 60)
    success = upload_test_image()
    if success:
        print("\n✅ 上传完成！")
    else:
        print("\n❌ 上传失败！")
        sys.exit(1)

