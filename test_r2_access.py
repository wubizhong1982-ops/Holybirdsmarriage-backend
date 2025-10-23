#!/usr/bin/env python
"""
测试R2访问和文件存在性
"""
import os
import django
import boto3
from botocore.exceptions import ClientError

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

def test_r2_access():
    print('🔍 测试R2访问...')
    
    # 创建S3客户端
    s3_client = boto3.client(
        's3',
        endpoint_url='https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com',
        aws_access_key_id='b2f9910ab51390d3176f380fdb67cd46',
        aws_secret_access_key='57e6daea1e751197d8d764ffc1e5895b06027a9bffb9786e804243b6b05e30d5',
        region_name='auto'
    )
    
    bucket_name = 'holy-marriage'
    
    try:
        # 列出bucket中的文件
        print(f'📁 列出bucket {bucket_name} 中的文件...')
        response = s3_client.list_objects_v2(Bucket=bucket_name, Prefix='original_images/')
        
        if 'Contents' in response:
            print(f'找到 {len(response["Contents"])} 个文件:')
            for obj in response['Contents'][:5]:  # 只显示前5个
                print(f'  - {obj["Key"]} ({obj["Size"]} bytes)')
        else:
            print('❌ bucket中没有文件')
            
        # 检查特定文件
        file_key = 'original_images/IMG_4036.JPEG'
        print(f'\n🔍 检查文件: {file_key}')
        
        try:
            response = s3_client.head_object(Bucket=bucket_name, Key=file_key)
            print(f'✅ 文件存在: {response["ContentLength"]} bytes')
            print(f'Content-Type: {response.get("ContentType", "N/A")}')
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                print('❌ 文件不存在')
            else:
                print(f'❌ 错误: {e}')
                
        # 测试生成预签名URL
        print(f'\n🔗 生成预签名URL...')
        try:
            presigned_url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': file_key},
                ExpiresIn=3600
            )
            print(f'预签名URL: {presigned_url}')
        except Exception as e:
            print(f'❌ 生成预签名URL失败: {e}')
            
    except Exception as e:
        print(f'❌ R2访问错误: {e}')

if __name__ == "__main__":
    test_r2_access()
