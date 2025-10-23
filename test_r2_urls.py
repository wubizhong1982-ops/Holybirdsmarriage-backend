#!/usr/bin/env python
"""
测试不同的R2 URL格式
"""
import requests

def test_r2_urls():
    print('🔍 测试不同的R2 URL格式...')
    
    # 测试不同的URL格式
    urls_to_test = [
        # 格式1: 使用自定义域名
        'https://holy-marriage.e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/original_images/IMG_4036.JPEG',
        
        # 格式2: 使用S3 API端点
        'https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/holy-marriage/original_images/IMG_4036.JPEG',
        
        # 格式3: 使用images路径
        'https://holy-marriage.e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/images/IMG_4036.original.jpg',
        
        # 格式4: 使用S3 API端点 + images路径
        'https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/holy-marriage/images/IMG_4036.original.jpg',
    ]
    
    for i, url in enumerate(urls_to_test, 1):
        print(f'\n🔗 测试URL {i}: {url}')
        try:
            response = requests.head(url, timeout=10)
            print(f'✅ 状态码: {response.status_code}')
            if response.status_code == 200:
                print(f'✅ Content-Type: {response.headers.get("Content-Type", "N/A")}')
                print(f'✅ Content-Length: {response.headers.get("Content-Length", "N/A")}')
        except requests.exceptions.RequestException as e:
            print(f'❌ 错误: {e}')

if __name__ == "__main__":
    test_r2_urls()
