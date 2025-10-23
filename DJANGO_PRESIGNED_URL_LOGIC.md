# Django预签名URL实现逻辑详解

## 🔍 **核心实现位置**

### 1. 主要文件位置
```
.venv/Lib/site-packages/storages/backends/s3.py
├── S3Storage类 (第668-700行)
└── url()方法 - 预签名URL生成的核心逻辑
```

### 2. 配置位置
```
config/settings/local.py (第116-136行)
config/settings/production.py (第124-144行)
├── STORAGES配置
├── querystring_auth: True
├── querystring_expire: 3600
└── default_acl: "private"
```

## 🔄 **预签名URL生成流程**

### 步骤1: Django调用
```python
# 在Wagtail或Django模型中
image.file.url  # 调用Django的FileField.url属性
```

### 步骤2: Django存储系统
```python
# django/core/files/storage/__init__.py
def url(self, name):
    return self._storage.url(name)
```

### 步骤3: S3Storage.url()方法
```python
# storages/backends/s3.py 第668-700行
def url(self, name, parameters=None, expire=None, http_method=None):
    # 1. 标准化文件名
    name = self._normalize_name(clean_name(name))
    
    # 2. 设置过期时间
    if expire is None:
        expire = self.querystring_expire  # 3600秒
    
    # 3. 检查是否使用自定义域名
    if self.custom_domain:
        # 使用CloudFront签名（我们没使用）
        ...
    else:
        # 4. 构建参数
        params = {"Bucket": self.bucket.name, "Key": name}
        
        # 5. 选择连接类型
        connection = (
            self.connection if self.querystring_auth 
            else self.unsigned_connection
        )
        
        # 6. 生成预签名URL
        url = connection.meta.client.generate_presigned_url(
            "get_object", 
            Params=params, 
            ExpiresIn=expire, 
            HttpMethod=http_method
        )
        return url
```

### 步骤4: boto3生成预签名URL
```python
# boto3内部实现
def generate_presigned_url(self, ClientMethod, Params=None, ExpiresIn=3600):
    # 1. 使用AWS签名算法v4
    # 2. 生成签名参数
    # 3. 返回带签名的URL
```

## 🔐 **安全机制详解**

### 1. 签名参数
生成的URL包含以下安全参数：
```
X-Amz-Algorithm=AWS4-HMAC-SHA256
X-Amz-Credential=ACCESS_KEY_ID/20251023/auto/s3/aws4_request
X-Amz-Date=20251023T205647Z
X-Amz-Expires=3600
X-Amz-SignedHeaders=host
X-Amz-Signature=ed7c198753ab215782777caa2adf7498cab8737a4d1a2ee7b1b9cd9b1badf4ae
```

### 2. 安全特性
- **时间限制**: URL在1小时后自动失效
- **签名验证**: 每次访问都验证AWS签名
- **权限控制**: 只有有R2访问密钥的用户才能生成有效URL
- **防篡改**: 任何URL参数的修改都会导致签名验证失败

## 📁 **文件存储结构**

### R2 Bucket结构
```
holy-marriage/
├── original_images/
│   ├── IMG_4036.JPEG
│   └── PingMuJieTu_2025-09-11_204756.png
├── images/
│   ├── IMG_4036.max-165x165.jpg
│   └── IMG_4036.width-800.jpg
└── test_presigned.txt
```

### Django文件路径映射
```python
# 数据库存储
file.name = "original_images/IMG_4036.JPEG"

# R2存储路径
R2_URL = "https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/holy-marriage/original_images/IMG_4036.JPEG"

# 预签名URL
PRESIGNED_URL = R2_URL + "?X-Amz-Algorithm=...&X-Amz-Signature=..."
```

## ⚙️ **配置参数说明**

### 关键配置项
```python
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": "holy-marriage",
            "endpoint_url": "https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com",
            "access_key": "R2_ACCESS_KEY_ID",
            "secret_key": "R2_SECRET_ACCESS_KEY",
            "default_acl": "private",        # 文件设为私有
            "querystring_auth": True,        # 启用预签名URL
            "querystring_expire": 3600,      # URL过期时间（秒）
            "use_ssl": True,                 # 使用HTTPS
        },
    },
}
```

## 🔧 **自定义实现示例**

### 1. 自定义过期时间
```python
# 生成2小时过期的URL
url = storage.url('file.jpg', expire=7200)
```

### 2. 自定义HTTP方法
```python
# 生成PUT方法的预签名URL
url = storage.url('file.jpg', http_method='PUT')
```

### 3. 添加额外参数
```python
# 添加自定义查询参数
url = storage.url('file.jpg', parameters={'response-content-disposition': 'attachment'})
```

## 🚨 **安全注意事项**

### 1. 密钥管理
- ✅ 使用环境变量存储R2密钥
- ✅ 定期轮换访问密钥
- ❌ 不要在代码中硬编码密钥

### 2. URL安全
- ✅ 设置合理的过期时间
- ✅ 监控URL使用情况
- ❌ 不要分享预签名URL到公共渠道

### 3. 权限控制
- ✅ 文件设为私有访问
- ✅ 使用预签名URL控制访问
- ❌ 不要启用公共读取权限

## 📊 **性能优化**

### 1. 连接池
```python
# 复用boto3连接
connection = self.connection  # 已缓存的连接
```

### 2. 缓存策略
```python
# Django缓存预签名URL
from django.core.cache import cache

def get_cached_url(file_path):
    cache_key = f"presigned_url_{file_path}"
    url = cache.get(cache_key)
    if not url:
        url = storage.url(file_path)
        cache.set(cache_key, url, 3000)  # 缓存50分钟
    return url
```

## 🐛 **常见问题排查**

### 1. URL不包含签名参数
**原因**: `custom_domain`设置导致跳过预签名逻辑
**解决**: 移除`custom_domain`配置

### 2. 直接访问成功
**原因**: R2 bucket的Public Development URL未禁用
**解决**: 在Cloudflare控制台禁用公共访问

### 3. URL过期太快
**原因**: `querystring_expire`设置过小
**解决**: 增加过期时间值

### 4. 签名验证失败
**原因**: 系统时间不同步或密钥错误
**解决**: 检查系统时间和R2密钥配置
