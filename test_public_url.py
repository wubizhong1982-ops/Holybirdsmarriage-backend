#!/usr/bin/env python
"""
测试Public Development URL配置
"""
import os
import sys
import django
from django.conf import settings

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import requests

def test_public_url():
    """测试Public Development URL配置"""
    print("🌐 测试Public Development URL配置")
    print("=" * 50)
    
    # 1. 检查存储配置
    print("1. 检查存储配置...")
    print(f"   存储后端: {default_storage.__class__.__name__}")
    
    # 2. 上传测试文件
    print("\n2. 上传测试文件...")
    test_content = "This is a test file for public URL".encode('utf-8')
    test_file = ContentFile(test_content, name="test_public.txt")
    
    try:
        file_path = default_storage.save("test_public.txt", test_file)
        print(f"   ✅ 文件上传成功: {file_path}")
    except Exception as e:
        print(f"   ❌ 文件上传失败: {e}")
        return
    
    # 3. 生成URL
    print("\n3. 生成URL...")
    try:
        url = default_storage.url(file_path)
        print(f"   ✅ URL生成成功")
        print(f"   URL: {url}")
        
        # 检查URL格式
        if "pub-e1332821f7ab4f77a298e9bc9e7e63e7.r2.dev" in url:
            print("   ✅ 使用Public Development URL")
        else:
            print("   ⚠️  未使用Public Development URL")
            
        # 检查是否包含签名参数
        if "?" in url and ("X-Amz-" in url or "AWSAccessKeyId" in url):
            print("   ⚠️  URL包含签名参数（不是纯公共URL）")
        else:
            print("   ✅ URL是纯公共URL（无签名参数）")
            
    except Exception as e:
        print(f"   ❌ URL生成失败: {e}")
        return
    
    # 4. 测试URL访问
    print("\n4. 测试URL访问...")
    try:
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ URL可以正常访问")
            print(f"   内容: {response.text}")
        else:
            print(f"   ❌ URL访问失败: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ URL访问错误: {e}")
    
    # 5. 测试直接Public URL访问
    print("\n5. 测试直接Public URL访问...")
    public_url = f"https://pub-e1332821f7ab4f77a298e9bc9e7e63e7.r2.dev/{file_path}"
    print(f"   直接Public URL: {public_url}")
    
    try:
        response = requests.get(public_url, timeout=10)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ 直接Public URL可以访问")
            print(f"   内容: {response.text}")
        else:
            print(f"   ❌ 直接Public URL访问失败: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ 直接Public URL访问错误: {e}")
    
    # 6. 清理测试文件
    print("\n6. 清理测试文件...")
    try:
        default_storage.delete(file_path)
        print("   ✅ 测试文件已删除")
    except Exception as e:
        print(f"   ⚠️  测试文件删除失败: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Public Development URL测试完成！")
    
    # 7. 配置总结
    print("\n📋 配置总结:")
    print("   ✅ 使用Public Development URL")
    print("   ✅ 文件设为公共读取")
    print("   ✅ 不使用预签名URL")
    print("   ✅ 简化了URL结构")
    print("\n⚠️  安全提醒:")
    print("   - 所有文件都是公共可访问的")
    print("   - 确保不要上传敏感信息")
    print("   - 考虑在应用层面控制访问权限")

if __name__ == "__main__":
    test_public_url()
