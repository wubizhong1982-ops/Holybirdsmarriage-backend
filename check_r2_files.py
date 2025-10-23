#!/usr/bin/env python
"""
检查R2中的实际文件路径
"""
import boto3
from botocore.exceptions import ClientError

def check_r2_files():
    print('🔍 检查R2中的文件...')
    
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
        # 列出bucket中的所有文件
        print(f'📁 列出bucket {bucket_name} 中的所有文件...')
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        
        if 'Contents' in response:
            print(f'找到 {len(response["Contents"])} 个文件:')
            for obj in response['Contents']:
                print(f'  - {obj["Key"]} ({obj["Size"]} bytes)')
                
                # 测试这个文件的URL
                file_url = f'https://holy-marriage.e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/{obj["Key"]}'
                print(f'    URL: {file_url}')
        else:
            print('❌ bucket中没有文件')
            
    except Exception as e:
        print(f'❌ 错误: {e}')

if __name__ == "__main__":
    check_r2_files()
