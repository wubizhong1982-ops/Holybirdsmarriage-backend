# Holy Marriage Backend API 文档

## 目录

1. [项目概述](#项目概述)
2. [认证与授权](#认证与授权)
3. [用户管理 API](#用户管理-api)
4. [客户认证 API](#客户认证-api)
5. [客户端问卷与答案 API](#客户端问卷与答案-api)
6. [内容管理 API (Wagtail CMS)](#内容管理-api-wagtail-cms)
7. [业务数据 API](#业务数据-api)
8. [邮件功能 API](#邮件功能-api)
9. [数据导出 API](#数据导出-api)
10. [API 文档和 Schema](#api-文档和-schema)
11. [数据模型说明](#数据模型说明)
12. [错误码说明](#错误码说明)
13. [业务规则说明](#业务规则说明)

---

## 项目概述

### 技术栈
- **框架**: Django + Django REST Framework (DRF)
- **CMS**: Wagtail
- **数据库**: PostgreSQL
- **认证**: Token Authentication
- **API 文档**: drf-spectacular (OpenAPI/Swagger)

### 基础 URL
- **开发环境**: `http://localhost:8000`
- **生产环境**: `https://holy-birds-backend.onrender.com`

### API 前缀
所有 API 端点均以 `/api/` 开头。

---

## 认证与授权

### Token 认证

系统使用 Django REST Framework 的 Token 认证机制。

#### 获取认证 Token

**端点**: `POST /api/auth-token/`

**功能**: 通过用户名和密码获取认证 token，用于后续 API 请求的身份验证。

**请求参数**:
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```

**响应示例** (200 OK):
```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

**错误响应** (400 Bad Request):
```json
{
  "non_field_errors": ["无法使用提供的认证信息登录。"]
}
```

**使用方式**: 在后续请求的 HTTP Header 中添加：
```
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

### 权限要求

大部分 API 端点需要用户登录（`IsAuthenticated` 或 `LoginRequiredMixin`）。部分只读端点允许未认证访问（`IsAuthenticatedOrReadOnly`）。

---

## 用户管理 API

### 获取当前用户信息

**端点**: `GET /api/users/me/`

**功能**: 获取当前登录用户的详细信息。

**权限**: 需要认证

**响应示例** (200 OK):
```json
{
  "name": "张三",
  "url": "http://example.com/api/users/1/"
}
```

### 获取用户列表

**端点**: `GET /api/users/`

**功能**: 获取用户列表（仅返回当前登录用户的信息）。

**权限**: 需要认证

**响应示例** (200 OK):
```json
[
  {
    "name": "张三",
    "url": "http://example.com/api/users/1/"
  }
]
```

### 获取单个用户详情

**端点**: `GET /api/users/{id}/`

**功能**: 获取指定用户的详细信息。

**权限**: 需要认证（只能获取自己的信息）

**路径参数**:
- `id` (integer): 用户 ID

**响应示例** (200 OK):
```json
{
  "name": "张三",
  "url": "http://example.com/api/users/1/"
}
```

### 更新用户信息

**端点**: `PATCH /api/users/{id}/` 或 `PUT /api/users/{id}/`

**功能**: 更新用户信息（只能更新自己的信息）。

**权限**: 需要认证

**请求体示例**:
```json
{
  "name": "新名称"
}
```

**响应示例** (200 OK):
```json
{
  "name": "新名称",
  "url": "http://example.com/api/users/1/"
}
```

---

## 客户认证 API

### 客户注册

**端点**: `POST /api/business/clients/register/`

**功能**: 客户注册，创建新客户账户和资料。

**权限**: 公开访问（无需认证）

**请求参数**:
- `email` (string, 必需): 邮箱地址（必须唯一）
- `password` (string, 必需): 密码（最少6个字符）
- `phone` (string, 必需): 手机号（必须唯一）
- `first_name` (string, 可选): 名
- `last_name` (string, 可选): 姓
- `country` (string, 必需): 国家
- `postal_code` (string, 必需): 邮编
- `age` (integer, 必需): 年龄（1-150）
- `gender` (string, 必需): 性别
- `avatar` (file, 可选): 头像图片
- `full_body_photo` (file, 可选): 远景照片

**请求示例** (multipart/form-data):
```
email: client@example.com
password: password123
phone: 13800000001
first_name: 张
last_name: 三
country: 中国
postal_code: 100000
age: 25
gender: male
avatar: [图片文件]
full_body_photo: [图片文件]
```

**响应示例** (201 Created):
```json
{
  "success": true,
  "message": "注册成功，请等待管理员验证",
  "client": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "client@example.com",
    "phone": "13800000001",
    "first_name": "张",
    "last_name": "三",
    "full_name": "张 三",
    "membership_level": 1,
    "is_verified": false,
    "avatar_url": "http://example.com/media/images/avatar.jpg",
    "full_body_photo_url": "http://example.com/media/images/full_body.jpg",
    "profile": {
      "gender": "male",
      "age": 25,
      "country": "中国",
      "city": null,
      "postal_code": "100000",
      "income": null
    },
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**错误响应** (400 Bad Request):
```json
{
  "success": false,
  "errors": {
    "email": ["该邮箱已被注册"],
    "phone": ["该手机号已被注册"]
  }
}
```

**业务规则**:
- 注册后账户默认未验证（`is_verified=false`），需要管理员验证后才能登录
- 默认会员等级为普通会员（`membership_level=1`）
- 头像和远景照片会自动上传到Wagtail的"Client Images" collection
- 图片上传失败不会阻止注册，但会记录错误日志

### 邮编查询（国家/城市）

**端点**: `GET /api/business/postal-lookup/`

**功能**: 根据国家与邮编查询对应的国家名与城市名（英文）。后端调用 [Zippopotam](https://zippopotam.us/) 免费接口，返回统一英文地名，供注册等场景使用（如根据用户输入的邮编自动带出国家、城市并展示）。

**权限**: 公开访问（无需认证）

**查询参数**:
- `country` (string, 必需): 国家，支持以下任一形式：
  - ISO 3166-1 两字母代码：`ca`（加拿大）、`us`（美国）、`cn`（中国）、`gb`（英国）、`au`（澳大利亚）、`de`（德国）、`fr`（法国）等
  - 英文名：`canada`、`usa`、`china`、`australia`、`germany`、`france` 等
- `postal_code` (string, 必需): 邮编（空格会被自动去除）

**请求示例**:
```
GET /api/business/postal-lookup/?country=ca&postal_code=M5H2N2
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "country": "Canada",
  "city": "Toronto",
  "state": "Ontario",
  "postal_code": "M5H 2N2"
}
```

**错误响应** (400 Bad Request - 缺少参数):
```json
{
  "success": false,
  "error": "缺少参数 country 或 postal_code"
}
```

**错误响应** (400 Bad Request - 不支持的国家):
```json
{
  "success": false,
  "error": "不支持的国家: xxx，请使用 ISO 两字母代码（如 ca, us, cn）或英文名（如 canada, usa, china）"
}
```

**错误响应** (404 Not Found - 未找到该邮编):
```json
{
  "success": false,
  "error": "未找到该邮编对应的地址"
}
```

**错误响应** (502 Bad Gateway - 邮编服务不可用):
```json
{
  "success": false,
  "error": "无法连接邮编查询服务，请稍后重试"
}
```

**业务规则**:
- 返回的地名为英文（Zippopotam 仅提供英文），前端可统一按英文展示
- 支持 60+ 国家/地区，具体以 Zippopotam 支持为准
- `state` 为州/省名称（若有），可选用于展示

### 允许的国家列表

**端点**: `GET /api/business/countries/`

**功能**: 返回当前项目允许选择的国家列表（仅加拿大、中国），供注册页、查看会员筛选等下拉使用。

**权限**: 公开访问（无需认证）

**响应示例** (200 OK):
```json
{
  "success": true,
  "data": [
    { "code": "ca", "name": "Canada" },
    { "code": "cn", "name": "China" }
  ]
}
```

**字段说明**:
- `code`: 国家代码（ISO 两字母，用于邮编查询等）
- `name`: 国家英文名称（用于展示及提交后端）

### 客户登录

**端点**: `POST /api/business/clients/login/`

**功能**: 客户登录，获取认证Token。

**权限**: 公开访问（无需认证）

**请求参数**:
- `email` (string, 必需): 邮箱地址
- `password` (string, 必需): 密码

**请求示例**:
```json
{
  "email": "client@example.com",
  "password": "password123"
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "登录成功",
  "token": "dGhpc2lzYXZlcnlsb25ndG9rZW5zdHJpbmd0aGF0aXN1c2VkZm9yYXV0aGVudGljYXRpb24",
  "client": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "client@example.com",
    "phone": "13800000001",
    "first_name": "张",
    "last_name": "三",
    "full_name": "张 三",
    "membership_level": 1,
    "is_verified": true,
    "avatar_url": "http://example.com/media/images/avatar.jpg",
    "full_body_photo_url": "http://example.com/media/images/full_body.jpg",
    "profile": {
      "gender": "male",
      "age": 25,
      "country": "中国",
      "city": null,
      "postal_code": "100000",
      "income": null
    },
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**错误响应** (400 Bad Request):
```json
{
  "success": false,
  "errors": {
    "email": ["邮箱或密码错误"]
  }
}
```

**错误响应** (400 Bad Request - 账户未验证):
```json
{
  "success": false,
  "errors": {
    "email": ["账户尚未验证，请联系管理员"]
  }
}
```

**使用方式**: 在后续请求的 HTTP Header 中添加：
```
Authorization: Token dGhpc2lzYXZlcnlsb25ndG9rZW5zdHJpbmd0aGF0aXN1c2VkZm9yYXV0aGVudGljYXRpb24
```

**业务规则**:
- 只有已验证的账户（`is_verified=true`）才能登录
- Token有效期为30天
- 每次登录会创建新的Token（旧Token保留，支持多设备登录）

### 获取客户信息

**端点**: `GET /api/business/clients/profile/`

**功能**: 获取当前登录客户的详细信息。

**权限**: 需要Token认证

**请求头**:
```
Authorization: Token <token_key>
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "client": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "client@example.com",
    "phone": "13800000001",
    "first_name": "张",
    "last_name": "三",
    "full_name": "张 三",
    "membership_level": 1,
    "is_verified": true,
    "avatar_url": "http://example.com/media/images/avatar.jpg",
    "full_body_photo_url": "http://example.com/media/images/full_body.jpg",
    "profile": {
      "gender": "male",
      "age": 25,
      "country": "中国",
      "city": null,
      "postal_code": "100000",
      "income": null
    },
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**错误响应** (401 Unauthorized):
```json
{
  "success": false,
  "error": "未提供有效的认证Token"
}
```

**错误响应** (401 Unauthorized - Token过期):
```json
{
  "success": false,
  "error": "Token已过期，请重新登录"
}
```

---

## 客户端问卷与答案 API

以下接口供 C 端「我的主页」等场景使用：获取注册问卷章节、按章节拉题、查询已填答案、提交/更新答案。**均需客户 Token 认证**。错误响应中统一包含 `error`（可展示给用户）和可选 `error_code`（便于前端分支处理）、`detail`（补充说明）。

**通用认证错误**（以下 4 个接口在 Token 缺失/无效/过期时均可能返回）：

| 场景 | HTTP | error | error_code |
|------|------|-------|------------|
| 未提供 Token | 401 | 未提供认证信息 | MISSING_TOKEN |
| Token 无效 | 401 | 无效的登录凭证 | INVALID_TOKEN |
| Token 过期 | 401 | 登录已过期 | TOKEN_EXPIRED |

---

### 获取问卷及章节列表（客户）

**端点**: `GET /api/business/clients/questionnaire-sections/`

**功能**: 获取注册问卷及其章节列表，用于「我的主页」展示可填写的问卷模块；可选返回当前客户在各章节的完成进度。

**权限**: 需客户 Token

**请求头**: `Authorization: Token <token_key>`

**查询参数**:
- `questionnaire_id` (UUID, 可选): 只返回指定问卷；不传则返回所有注册问卷（排除期望问卷）。
- `include_progress` (可选): 为 `true`/`1`/`yes` 时在每章节下返回当前客户的进度（`status`、`progress_pct`），默认 `true`。

**响应示例** (200 OK):
```json
{
  "success": true,
  "data": [
    {
      "questionnaire_id": "550e8400-e29b-41d4-a716-446655440001",
      "questionnaire_name": "注册问卷",
      "sections": [
        {
          "id": "550e8400-e29b-41d4-a716-446655440002",
          "key": "basic_info",
          "name": "Basic Info",
          "cn_name": "个人信息",
          "order_index": 1,
          "progress": {
            "status": "completed",
            "progress_pct": 100.0
          }
        }
      ]
    }
  ]
}
```

**错误响应** (400 Bad Request - questionnaire_id 格式无效):
```json
{
  "success": false,
  "error": "问卷 ID 格式无效",
  "error_code": "INVALID_QUESTIONNAIRE_ID"
}
```

**错误响应** (404 Not Found - 指定问卷不存在):
```json
{
  "success": false,
  "error": "未找到该问卷",
  "error_code": "QUESTIONNAIRE_NOT_FOUND"
}
```

---

### 按章节获取题目列表（客户）

**端点**: `GET /api/business/clients/questions/`

**功能**: 按章节获取题目列表（仅 `is_active` 题目），供答题/编辑页渲染题目。

**权限**: 需客户 Token

**请求头**: `Authorization: Token <token_key>`

**查询参数**:
- `section_id` (UUID, 必需): 章节 ID。

**响应示例** (200 OK):
```json
{
  "success": true,
  "section_id": "550e8400-e29b-41d4-a716-446655440002",
  "section_key": "basic_info",
  "section_name": "个人信息",
  "questions": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440003",
      "questionnaire_id": "550e8400-e29b-41d4-a716-446655440001",
      "section_id": "550e8400-e29b-41d4-a716-446655440002",
      "order_index": 1,
      "prompt": "您的学历？",
      "prompt_en": "What is your education?",
      "question_type": "single_choice",
      "is_required": true,
      "placeholder": null,
      "placeholder_en": null,
      "config": { "options": [...] },
      "is_active": true
    }
  ]
}
```

**错误响应** (400 Bad Request - 缺少 section_id):
```json
{
  "success": false,
  "error": "缺少参数 section_id",
  "error_code": "MISSING_SECTION_ID",
  "detail": "请传入 section_id 查询参数"
}
```

**错误响应** (400 Bad Request - section_id 格式无效):
```json
{
  "success": false,
  "error": "section_id 格式无效",
  "error_code": "INVALID_SECTION_ID"
}
```

**错误响应** (404 Not Found):
```json
{
  "success": false,
  "error": "未找到该章节",
  "error_code": "SECTION_NOT_FOUND"
}
```

**错误响应** (403 Forbidden - 该章节为期望问卷，不可填写):
```json
{
  "success": false,
  "error": "该章节不属于可填写的注册问卷",
  "error_code": "SECTION_NOT_ALLOWED"
}
```

---

### 获取当前客户已填答案

**端点**: `GET /api/business/clients/answers/`

**功能**: 获取当前客户在指定章节或问卷下的已填答案（仅 `is_current=true` 的当前答案）。

**权限**: 需客户 Token

**请求头**: `Authorization: Token <token_key>`

**查询参数**（至少传其一）:
- `section_id` (UUID, 可选): 只返回该章节下的答案。
- `questionnaire_id` (UUID, 可选): 返回该问卷下所有章节的答案。

**响应示例** (200 OK):
```json
{
  "success": true,
  "answers": [
    {
      "question_id": "550e8400-e29b-41d4-a716-446655440003",
      "answer_type": "single_choice",
      "value": "university",
      "updated_at": "2024-01-15T10:00:00Z"
    },
    {
      "question_id": "550e8400-e29b-41d4-a716-446655440004",
      "answer_type": "range",
      "value": { "min": 25, "max": 35 },
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

**错误响应** (400 Bad Request - 未传任何筛选):
```json
{
  "success": false,
  "error": "请至少提供 section_id 或 questionnaire_id 之一",
  "error_code": "MISSING_FILTER",
  "detail": "查询参数 section_id 与 questionnaire_id 不能同时为空"
}
```

**错误响应** (400 Bad Request - section_id 格式无效):
```json
{
  "success": false,
  "error": "section_id 格式无效",
  "error_code": "INVALID_SECTION_ID"
}
```

---

### 提交/更新答案

**端点**: `POST /api/business/clients/answers/submit/`

**功能**: 提交或更新当前客户在某章节下的答案。按题目逐条校验；部分失败时仍会保存成功项，并在响应中返回 `errors` 列表供前端逐条展示。

**权限**: 需客户 Token

**请求头**: `Authorization: Token <token_key>`  
**Content-Type**: `application/json`

**请求体**:
- `section_id` (string, 必需): 章节 UUID。
- `answers` (array, 必需): 答案数组，每项为对象：
  - `question_id` (string, 必需): 题目 UUID。
  - `answer_type` (string, 必需): 与题目类型一致，如 `short_text`、`integer`、`range`、`single_choice`、`multi_choice`。
  - `value`: 根据类型：`short_text` 为字符串；`integer` 为数字；`range` 为 `{ "min": number, "max": number }`；选择题为可序列化 JSON（如字符串、数组等）。

**请求示例**:
```json
{
  "section_id": "550e8400-e29b-41d4-a716-446655440002",
  "answers": [
    { "question_id": "550e8400-e29b-41d4-a716-446655440003", "answer_type": "single_choice", "value": "university" },
    { "question_id": "550e8400-e29b-41d4-a716-446655440004", "answer_type": "range", "value": { "min": 25, "max": 35 } }
  ]
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "已保存 2 条答案",
  "saved_count": 2,
  "errors": null
}
```

**部分成功时**（部分题目校验失败，其余已保存）:
```json
{
  "success": true,
  "message": "已保存 1 条答案",
  "saved_count": 1,
  "errors": [
    { "index": 1, "question_id": "550e8400-...", "error": "问题不存在或不属于本章节", "error_code": "QUESTION_NOT_FOUND" }
  ]
}
```

**错误响应** (400 Bad Request - 请求体不是对象):
```json
{
  "success": false,
  "error": "请求体必须为 JSON 对象",
  "error_code": "INVALID_BODY"
}
```

**错误响应** (400 Bad Request - 缺少 section_id):
```json
{
  "success": false,
  "error": "缺少 section_id",
  "error_code": "MISSING_SECTION_ID"
}
```

**错误响应** (400 Bad Request - answers 不是数组):
```json
{
  "success": false,
  "error": "answers 必须为数组",
  "error_code": "INVALID_ANSWERS_FORMAT"
}
```

**错误响应** (400 Bad Request - section_id 格式无效):
```json
{
  "success": false,
  "error": "section_id 格式无效",
  "error_code": "INVALID_SECTION_ID"
}
```

**错误响应** (404 Not Found - 章节不存在):
```json
{
  "success": false,
  "error": "未找到该章节",
  "error_code": "SECTION_NOT_FOUND"
}
```

**错误响应** (403 Forbidden - 该章节为期望问卷):
```json
{
  "success": false,
  "error": "该章节不属于可填写的注册问卷",
  "error_code": "SECTION_NOT_ALLOWED"
}
```

**单条答案校验失败**（在 `errors` 数组中，每项可能包含 `index`、`question_id`、`error`、`error_code`）:
- `INVALID_ANSWER_ITEM`: 答案项必须为对象
- `MISSING_QUESTION_ID`: 缺少 question_id
- `INVALID_QUESTION_ID`: question_id 格式无效
- `QUESTION_NOT_FOUND`: 问题不存在或不属于本章节
- `ANSWER_TYPE_MISMATCH`: 答案类型与题目类型不一致
- `INVALID_INTEGER_VALUE`: 整数题答案须为数字
- `INVALID_RANGE_VALUE`: 范围题 min/max 须为数字
- `INVALID_RANGE_FORMAT`: 范围题答案须为 { min, max } 对象
- `INVALID_CHOICE_VALUE`: 选择题答案须为可序列化的 JSON

---

## 内容管理 API (Wagtail CMS)

### 首页内容

**端点**: `GET /api/pages/homepage/`

**功能**: 获取首页内容列表（只读）。

**权限**: 认证或只读

**查询参数**:
- `search` (string): 搜索标题、hero_title、hero_subtitle
- `ordering` (string): 排序字段，如 `-first_published_at`

**响应示例** (200 OK):
```json
[
  {
    "id": 1,
    "title": "首页",
    "slug": "home",
    "hero_title": "欢迎",
    "hero_subtitle": "欢迎来到我们的网站",
    "hero_image": "http://example.com/media/images/hero.jpg",
    "body": "...",
    "first_published_at": "2024-01-01T00:00:00Z",
    "last_published_at": "2024-01-01T00:00:00Z"
  }
]
```

### 活动页面（ActivityPage）

活动数据来自 Wagtail；**列表**与**详情**使用不同序列化器：列表为轻量字段（不含正文 StreamField），详情返回完整内容。统一使用站点**相对路径**字段 `path`（如 `/activities/ACT_20251024024542_c00c75d1/`），由前端按后端站点 origin 拼接完整 URL；**不再**返回 `full_url`。

#### 列表

**端点**: `GET /api/pages/activities/`

**功能**: 获取已发布活动列表（只读，轻量字段）。

**权限**: 认证或只读（未认证也可 GET）

**查询参数**:
- `activity_type` (string): 可选，`future`（精彩活动）或 `past`（往期活动）
- `search` (string): 搜索 `title`、`title_en`、摘要、地点
- `ordering` (string): 如 `start_date`、`-start_date`、`first_published_at`、`-first_published_at`

**响应示例** (200 OK):
```json
[
  {
    "id": 1,
    "activity_id": "ACT_20251024024542_c00c75d1",
    "title": "春季活动",
    "title_en": "Spring Activity",
    "slug": "ACT_20251024024542_c00c75d1",
    "activity_type": "future",
    "start_date": "2024-03-01T10:00:00+08:00",
    "end_date": "2024-03-05T18:00:00+08:00",
    "path": "/activities/ACT_20251024024542_c00c75d1/",
    "cover_image_url": "/media/images/original_images/2025/03/01/cover_20250301_120000.jpg"
  }
]
```

**字段说明（列表）**:
- `path`: Wagtail 页面相对路径，用于跳转后端托管的活动子页面。
- `cover_image_url`: 封面图片 URL（可能为相对路径，需与站点 origin 拼接）；无封面时为 `null`。

#### 详情

**端点**: `GET /api/pages/activities/{id}/`

**功能**: 按 Wagtail 页面主键 `id` 获取单条活动完整数据（含 `content` / `content_en` 等）。

**权限**: 认证或只读

**响应示例** (200 OK):
```json
{
  "id": 1,
  "activity_id": "ACT_20251024024542_c00c75d1",
  "title": "春季活动",
  "title_en": "Spring Activity",
  "slug": "ACT_20251024024542_c00c75d1",
  "activity_type": "future",
  "summary": "活动摘要",
  "summary_en": "Activity Summary",
  "start_date": "2024-03-01T10:00:00+08:00",
  "end_date": "2024-03-05T18:00:00+08:00",
  "location": "北京",
  "cost": "100.00",
  "cover_image": 42,
  "content": [],
  "content_en": [],
  "first_published_at": "2024-01-01T00:00:00Z",
  "last_published_at": "2024-01-01T00:00:00Z",
  "path": "/activities/ACT_20251024024542_c00c75d1/"
}
```

说明：`content` / `content_en` 为 Wagtail StreamField 的 JSON 结构；`cover_image` 为图片模型主键（整数）。

### 静态页面

**端点**: `GET /api/pages/static-pages/`

**功能**: 获取静态页面列表（只读）。

**权限**: 认证或只读

**查询参数**:
- `search` (string): 搜索标题
- `ordering` (string): 排序字段

**响应示例** (200 OK):
```json
[
  {
    "id": 1,
    "title": "关于我们",
    "slug": "about",
    "content": "...",
    "content_en": "...",
    "summary": "摘要",
    "cover_image": "http://example.com/media/images/about.jpg",
    "first_published_at": "2024-01-01T00:00:00Z",
    "last_published_at": "2024-01-01T00:00:00Z"
  }
]
```

### 内容模块

**端点**: `GET /api/pages/content-modules/`

**功能**: 获取内容模块列表（只读）。

**权限**: 认证或只读

**查询参数**:
- `search` (string): 搜索标题
- `ordering` (string): 排序字段

**响应示例** (200 OK):
```json
[
  {
    "id": 1,
    "title": "模块标题",
    "content": "模块内容",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

---

## 业务数据 API

### 问题管理 API

#### 获取问题列表

**端点**: `GET /api/business/questions/`

**功能**: 获取问题列表，可按章节筛选。

**权限**: 需要认证

**查询参数**:
- `section_id` (UUID, 可选): 筛选指定章节的问题

**响应示例** (200 OK):
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "questionnaire": "550e8400-e29b-41d4-a716-446655440001",
    "section": "550e8400-e29b-41d4-a716-446655440002",
    "order_index": 1,
    "prompt": "您的姓名是什么？",
    "prompt_en": "What is your name?",
    "question_type": "short_text",
    "is_required": true,
    "placeholder": "请输入姓名",
    "placeholder_en": "Please enter your name",
    "config": {},
    "is_active": true
  }
]
```

#### 获取单个问题

**端点**: `GET /api/business/questions/{question_id}/`

**功能**: 获取指定问题的详细信息。

**权限**: 需要认证

**路径参数**:
- `question_id` (UUID): 问题 ID

**响应示例** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "questionnaire": "550e8400-e29b-41d4-a716-446655440001",
  "section": "550e8400-e29b-41d4-a716-446655440002",
  "order_index": 1,
  "prompt": "您的姓名是什么？",
  "prompt_en": "What is your name?",
  "question_type": "short_text",
  "is_required": true,
  "placeholder": "请输入姓名",
  "placeholder_en": "Please enter your name",
  "config": {},
  "is_active": true
}
```

#### 创建问题

**端点**: `POST /api/business/questions/`

**功能**: 创建新问题。

**权限**: 需要认证

**请求体示例**:
```json
{
  "questionnaire": "550e8400-e29b-41d4-a716-446655440001",
  "section": "550e8400-e29b-41d4-a716-446655440002",
  "order_index": 1,
  "prompt": "您的姓名是什么？",
  "prompt_en": "What is your name?",
  "question_type": "short_text",
  "is_required": true,
  "placeholder": "请输入姓名",
  "placeholder_en": "Please enter your name",
  "config": {},
  "is_active": true
}
```

**问题类型说明**:
- `short_text`: 简短文本
- `single_choice`: 单选题（需要 `config.options` 数组）
- `multi_choice`: 多选题（需要 `config.options` 数组）
- `range`: 范围题（需要 `config.min` 和 `config.max`）

**选择题配置示例**:
```json
{
  "config": {
    "options": [
      {"label": "选项1", "label_en": "Option 1"},
      {"label": "选项2", "label_en": "Option 2"}
    ]
  }
}
```

**范围题配置示例**:
```json
{
  "config": {
    "min": 0,
    "max": 100
  }
}
```

**响应示例** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "问题创建成功"
}
```

**错误响应** (400 Bad Request):
```json
{
  "error": "缺少必需字段: prompt_en"
}
```

#### 更新问题

**端点**: `PUT /api/business/questions/{question_id}/`

**功能**: 更新指定问题。

**权限**: 需要认证

**路径参数**:
- `question_id` (UUID): 问题 ID

**请求体示例**:
```json
{
  "prompt": "更新后的问题",
  "prompt_en": "Updated question",
  "is_required": false
}
```

**响应示例** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "问题更新成功"
}
```

#### 删除问题

**端点**: `DELETE /api/business/questions/{question_id}/`

**功能**: 删除指定问题。

**权限**: 需要认证

**路径参数**:
- `question_id` (UUID): 问题 ID

**响应示例** (200 OK):
```json
{
  "message": "问题删除成功"
}
```

**错误响应** (400 Bad Request):
```json
{
  "error": "无法删除：该问题有 5 条相关的答案记录，请先删除相关答案"
}
```

### 客户笔记管理 API

#### 获取客户笔记列表

**端点**: `GET /api/business/clients/{client_id}/notes/`

**功能**: 获取指定客户的所有笔记列表。

**权限**: 需要认证（必须是该客户的负责人）

**路径参数**:
- `client_id` (UUID): 客户 ID

**响应示例** (200 OK):
```json
{
  "notes": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "user_id": 1,
      "title": "2024年01月15日",
      "content": "客户沟通记录...",
      "tags": null,
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z",
      "is_owner": true
    }
  ]
}
```

#### 获取单个笔记

**端点**: `GET /api/business/clients/{client_id}/notes/{note_id}/`

**功能**: 获取指定笔记的详细信息。

**权限**: 需要认证（必须是该客户的负责人）

**路径参数**:
- `client_id` (UUID): 客户 ID
- `note_id` (UUID): 笔记 ID

**响应示例** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": 1,
  "title": "2024年01月15日",
  "content": "客户沟通记录...",
  "tags": null,
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z",
  "is_owner": true
}
```

#### 创建笔记

**端点**: `POST /api/business/clients/{client_id}/notes/`

**功能**: 为客户创建新笔记。

**权限**: 需要认证（必须是该客户的负责人）

**路径参数**:
- `client_id` (UUID): 客户 ID

**请求体示例**:
```json
{
  "content": "这是笔记内容"
}
```

**响应示例** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "笔记创建成功"
}
```

**注意**: 标题会自动生成为当前日期（格式：YYYY年MM月DD日）

#### 更新笔记

**端点**: `PUT /api/business/clients/{client_id}/notes/{note_id}/`

**功能**: 更新指定笔记（只能更新自己创建的笔记）。

**权限**: 需要认证（必须是该客户的负责人，且是笔记创建者）

**路径参数**:
- `client_id` (UUID): 客户 ID
- `note_id` (UUID): 笔记 ID

**请求体示例**:
```json
{
  "content": "更新后的笔记内容",
  "title": "自定义标题"
}
```

**响应示例** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "笔记更新成功"
}
```

#### 删除笔记

**端点**: `DELETE /api/business/clients/{client_id}/notes/{note_id}/`

**功能**: 删除指定笔记（软删除，只能删除自己创建的笔记）。

**权限**: 需要认证（必须是该客户的负责人，且是笔记创建者）

**路径参数**:
- `client_id` (UUID): 客户 ID
- `note_id` (UUID): 笔记 ID

**响应示例** (200 OK):
```json
{
  "message": "笔记删除成功"
}
```

### 客户负责人管理 API

#### 设置客户负责人

**端点**: `PUT /api/business/clients/{client_id}/coordinator/`

**功能**: 为指定客户设置负责人。

**权限**: 需要认证

**路径参数**:
- `client_id` (UUID): 客户 ID

**请求体示例**:
```json
{
  "coordinator_id": 1
}
```

**业务规则**:
- 只有中级会员（membership_level=2）和高级会员（membership_level=3）可以拥有负责人
- 负责人必须是活跃用户

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "负责人设置成功",
  "coordinator": {
    "id": 1,
    "name": "张三",
    "email": "zhangsan@example.com"
  }
}
```

**错误响应** (400 Bad Request):
```json
{
  "error": "只有中级会员和高级会员可以拥有负责人"
}
```

#### 删除客户负责人

**端点**: `DELETE /api/business/clients/{client_id}/coordinator/`

**功能**: 删除指定客户的负责人。

**权限**: 需要认证

**路径参数**:
- `client_id` (UUID): 客户 ID

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "负责人已删除"
}
```

### 期望问卷问题管理 API

#### 获取期望问卷问题列表

**端点**: `GET /api/business/expectation-questions/`

**功能**: 获取期望问卷的问题引用列表。

**权限**: 需要认证

**查询参数**:
- `section_id` (UUID, 必需): 期望问卷章节 ID

**响应示例** (200 OK):
```json
[
  {
    "reference_id": "550e8400-e29b-41d4-a716-446655440000",
    "question_id": "550e8400-e29b-41d4-a716-446655440001",
    "expectation_section": "550e8400-e29b-41d4-a716-446655440002",
    "order_index": 1,
    "prompt": "原问题内容",
    "prompt_en": "Original question",
    "question_type": "short_text",
    "is_required": true,
    "placeholder": "占位符",
    "placeholder_en": "Placeholder",
    "config": {},
    "is_active": true
  }
]
```

#### 获取单个期望问卷问题

**端点**: `GET /api/business/expectation-questions/{reference_id}/`

**功能**: 获取指定期望问卷问题引用的详细信息。

**权限**: 需要认证

**路径参数**:
- `reference_id` (UUID): 问题引用 ID

**响应格式**: 同上

#### 创建期望问卷问题引用

**端点**: `POST /api/business/expectation-questions/`

**功能**: 为期望问卷创建问题引用（从注册问卷中选择问题）。

**权限**: 需要认证

**请求体示例**:
```json
{
  "expectation_section": "550e8400-e29b-41d4-a716-446655440002",
  "referenced_question_id": "550e8400-e29b-41d4-a716-446655440001",
  "order_index": 1
}
```

**业务规则**:
- 不能重复引用同一个问题
- 顺序索引不能重复

**响应示例** (201 Created):
```json
{
  "reference_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "问题引用创建成功"
}
```

#### 更新期望问卷问题引用

**端点**: `PUT /api/business/expectation-questions/{reference_id}/`

**功能**: 更新期望问卷问题引用（更换引用的原问题或调整顺序）。

**权限**: 需要认证

**路径参数**:
- `reference_id` (UUID): 问题引用 ID

**请求体示例**:
```json
{
  "referenced_question_id": "550e8400-e29b-41d4-a716-446655440003",
  "order_index": 2
}
```

**响应示例** (200 OK):
```json
{
  "reference_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "问题引用更新成功"
}
```

#### 删除期望问卷问题引用

**端点**: `DELETE /api/business/expectation-questions/{reference_id}/`

**功能**: 删除期望问卷问题引用。

**权限**: 需要认证

**路径参数**:
- `reference_id` (UUID): 问题引用 ID

**响应示例** (200 OK):
```json
{
  "message": "问题引用删除成功"
}
```

### 获取可用问题列表 API

**端点**: `GET /api/business/available-questions/`

**功能**: 获取所有可用于期望问卷的问题列表（所有注册问卷的问题），按问卷和章节分组。

**权限**: 需要认证

**查询参数**:
- `expectation_section_id` (UUID, 可选): 期望问卷章节 ID，用于标记已引用的问题

**响应示例** (200 OK):
```json
{
  "success": true,
  "questionnaires": [
    {
      "questionnaire_id": "550e8400-e29b-41d4-a716-446655440001",
      "questionnaire_name": "注册问卷",
      "sections": [
        {
          "section_id": "550e8400-e29b-41d4-a716-446655440002",
          "section_name": "基本信息",
          "section_key": "basic_info",
          "questions": [
            {
              "id": "550e8400-e29b-41d4-a716-446655440003",
              "order_index": 1,
              "prompt": "问题内容",
              "prompt_en": "Question content",
              "question_type": "short_text",
              "is_required": true,
              "placeholder": "占位符",
              "placeholder_en": "Placeholder",
              "config": {},
              "is_referenced": false
            }
          ]
        }
      ]
    }
  ]
}
```

### 首页展示会员（精选）

**端点**: `GET /api/business/clients/featured/`

**功能**: 获取首页展示用会员列表，按「Supreme 特权会员（未过期）> 高级会员(Gold) > 次级会员(Silver) > 普通会员(Brown)」排序，返回前 30 个。仅返回最少展示用字段，供首页会员展示区使用。

**权限**: 无需登录（`AllowAny`）。

**请求**: 无查询参数，无需请求体。

**响应示例** (200 OK):
```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "display_name": "张三",
      "avatar_url": "/media/images/xxx.fill-200x200.jpg"
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "display_name": "李四",
      "avatar_url": null
    }
  ]
}
```

**字段说明**:
- `id`: 客户 UUID
- `display_name`: 展示用名称（优先 first_name + last_name，否则 email 或 id）
- `avatar_url`: 头像图片 URL（相对路径），无头像时为 `null`

**排序规则**:
- 仅当 `supreme_expires_at > 当前时间` 视为 Supreme，排在最前
- 其次按 `membership_level` 降序：3(Gold) > 2(Silver) > 1(Brown)
- 同等级之间顺序不保证

**错误响应** (500):
```json
{
  "success": false,
  "error": "获取展示会员失败"
}
```

---

### 期望条件匹配

**端点**: `GET /api/business/clients/match-by-expectations/`

**功能**: 根据当前登录用户的期望条件（择偶标准）与其它用户的问卷答案计算匹配度，返回两种模式之一：仅 100% 匹配用户，或全部候选用户按匹配度排序。候选用户仅包含「至少有一条 ClientAnswers 记录」的客户，且不包含当前登录用户。

**权限**: 需要客户 Token（已登录客户）。

**请求头**:
```
Authorization: Token <client_token>
```

**查询参数**:
- `only_perfect` (string, 可选，默认 `false`): `true` 时只返回匹配度 100% 的用户列表；`false` 时返回全部候选用户，按匹配度从高到低、再按 `created_at` 升序排序，完全不匹配（0%）排在最后。
- `page` (integer, 可选，默认 1): 页码，用于分页。
- `page_size` (integer, 可选，默认 9，最大 100): 每页条数。

**响应** 包含 `data` 与 `pagination`（`page`、`page_size`、`total_count`、`total_pages`、`has_next`、`has_previous`）。

**响应示例** (200 OK):
```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "display_name": "李四",
      "avatar_url": "/media/images/xxx.fill-200x200.jpg",
      "match_score": 100
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440002",
      "display_name": "王五",
      "avatar_url": null,
      "match_score": 67
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 9,
    "total_count": 28,
    "total_pages": 4,
    "has_next": true,
    "has_previous": false
  }
}
```

**字段说明**:
- `id`: 客户 UUID
- `display_name`: 展示用名称（first_name + last_name 或 email）
- `avatar_url`: 头像 URL，无则为 `null`
- `match_score`: 匹配度，0–100 整数（加权：每条期望条件权重 1–5，匹配条目的权重和 / 总权重 * 100）

**匹配规则摘要**:
- 仅对当前用户已选入的期望条件（`ClientExpectationCriteriaWeight.weight >= 1`，最多 5 条）逐条与候选用户的当前答案（`ClientAnswers.is_current=True`）比较。
- **integer**：期望为单值或范围，候选人答案落在范围内即该条匹配。
- **range**：期望区间与候选人答案区间有重叠即匹配。
- **single_choice / multi_choice**：值相等或候选答案在配置的 `covered_option_ids` 内即匹配。
- 候选人某题无答案时，该条期望视为不匹配。

**错误响应** (401):
```json
{
  "success": false,
  "error": "需要客户登录"
}
```

**错误响应** (500):
```json
{
  "success": false,
  "error": "匹配失败"
}
```

---

### 获取客户列表

**端点**: `GET /api/business/clients/list/`

**功能**: 获取所有客户信息列表，支持多条件筛选和分页。

**权限**: 需要认证（**员工 Token** 或 **客户 Token** 均可）。已登录员工可查看客户列表用于管理；已登录客户可查看（筛选后的）客户列表用于浏览/匹配。

**请求头**:
```
Authorization: Token <token_key>
```
（`token_key` 可为员工登录后获取的 Token，或客户登录后获取的 Token。）

**查询参数**:
- `country` (string, 可选): 国家筛选（精确匹配）
- `city` (string, 可选): 城市筛选（模糊匹配）
- `gender` (string, 可选): 称谓/性别筛选（精确匹配，如 'male', 'female', '男', '女'）
- `age_min` (integer, 可选): 年龄最小值
- `age_max` (integer, 可选): 年龄最大值
- `income_min` (decimal, 可选): 收入最小值
- `income_max` (decimal, 可选): 收入最大值
- `page` (integer, 可选): 页码（默认1）
- `page_size` (integer, 可选): 每页数量（默认10）

**响应示例** (200 OK):
```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "first_name": "张",
      "last_name": "三",
      "gender": "male",
      "age": 25,
      "income": 50000.00,
      "country": "中国",
      "city": "北京"
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "first_name": "李",
      "last_name": "四",
      "gender": "female",
      "age": 28,
      "income": 60000.00,
      "country": "中国",
      "city": "上海"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 10,
    "total_pages": 5,
    "total_count": 50,
    "has_next": true,
    "has_previous": false
  }
}
```

**错误响应** (401 Unauthorized):
```json
{
  "success": false,
  "error": "未提供有效的认证Token"
}
```

**错误响应** (401 Unauthorized - Token过期):
```json
{
  "success": false,
  "error": "Token已过期，请重新登录"
}
```

**业务规则**:
- 需要有效的认证：支持**员工 Token**（后台管理）或**客户 Token**（C 端浏览/匹配）
- 支持多条件组合筛选
- 年龄和收入支持范围筛选（age_min/age_max, income_min/income_max）
- 城市筛选使用模糊匹配（包含指定字符串）
- 国家、称谓筛选使用精确匹配
- 默认每页返回10条记录，可通过page_size调整

---

## 邮件功能 API

### 发送邮件

**端点**: `POST /api/business/email/send/`

**功能**: 根据筛选条件或选中的客户列表批量发送邮件。

**权限**: 需要认证

**请求体示例**:
```json
{
  "subject": "邮件主题",
  "content": "<p>邮件内容（HTML格式）</p>",
  "is_html": true,
  "membership_level": 2,
  "country": "中国",
  "city": "北京",
  "date_from": "2024-01-01",
  "date_to": "2024-12-31",
  "selected_client_ids": []
}
```

**请求参数说明**:
- `subject` (string, 必需): 邮件主题
- `content` (string, 必需): 邮件内容（支持 HTML）
- `is_html` (boolean, 可选): 是否为 HTML 格式，默认 true
- `membership_level` (integer, 可选): 会员等级筛选（1=普通，2=中级，3=高级）
- `country` (string, 可选): 国家筛选
- `city` (string, 可选): 城市筛选（支持模糊匹配）
- `date_from` (string, 可选): 注册日期起始（格式：YYYY-MM-DD）
- `date_to` (string, 可选): 注册日期结束（格式：YYYY-MM-DD）
- `selected_client_ids` (array, 可选): 选中的客户 ID 列表（如果提供，优先使用此列表，忽略其他筛选条件）

**响应示例** (200 OK):
```json
{
  "success": true,
  "message": "邮件发送完成：成功 100 封，失败 2 封",
  "success_count": 100,
  "failed_count": 2,
  "total_count": 102,
  "failed_emails": [
    {
      "email": "invalid@example.com",
      "error": "SMTP错误信息"
    }
  ]
}
```

**注意**: `failed_emails` 只返回前 20 个失败的邮箱。

### 获取筛选后的客户列表

**端点**: `POST /api/business/email/clients/`

**功能**: 根据筛选条件获取符合条件的客户列表（用于邮件发送前预览）。

**权限**: 需要认证

**请求体示例**:
```json
{
  "membership_level": 2,
  "country": "中国",
  "city": "北京",
  "date_from": "2024-01-01",
  "date_to": "2024-12-31",
  "selected_client_ids": []
}
```

**响应示例** (200 OK):
```json
{
  "success": true,
  "count": 50,
  "clients": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "客户姓名",
      "email": "client@example.com",
      "country": "中国",
      "city": "北京",
      "membership_level": 2
    }
  ]
}
```

---

## 数据导出 API

### 导出客户 Excel

**端点**: `GET /api/business/export-clients-excel/`

**功能**: 根据筛选条件导出客户数据为 Excel 文件。

**权限**: 需要认证

**查询参数**:
- `membership_level` (integer, 可选): 会员等级筛选
- `country` (string, 可选): 国家筛选
- `city` (string, 可选): 城市筛选
- `date_from` (string, 可选): 注册日期起始（格式：YYYY-MM-DD）
- `date_to` (string, 可选): 注册日期结束（格式：YYYY-MM-DD）

**响应**: Excel 文件下载

**文件格式**: `.xlsx`

**包含字段**:
- 姓名
- 年龄
- 性别
- 收入
- 会员等级
- 国家
- 城市
- 注册日期

---

## API 文档和 Schema

### OpenAPI Schema

**端点**: `GET /api/schema/`

**功能**: 获取 OpenAPI 3.0 Schema（JSON 格式）。

**权限**: 公开访问

**响应**: OpenAPI JSON Schema

### Swagger UI 文档

**端点**: `GET /api/docs/`

**功能**: 访问交互式 API 文档（Swagger UI）。

**权限**: 公开访问

**说明**: 在浏览器中打开此端点可查看完整的 API 文档和进行 API 测试。

---

## 数据模型说明

### 用户模型 (User)

**表名**: `users`

**字段**:
- `id` (integer, PK): 用户 ID
- `email` (string, unique): 邮箱（作为用户名）
- `name` (string, nullable): 用户姓名
- `password` (string): 密码哈希
- `is_active` (boolean): 是否激活
- `is_admin_approved` (boolean): 是否已通过管理员审核
- `is_staff` (boolean): 是否为管理员
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

### 客户模型 (Clients)

**表名**: `clients`

**字段**:
- `id` (UUID, PK): 客户 ID
- `first_name` (string, nullable): 名
- `last_name` (string, nullable): 姓
- `email` (string, nullable, unique): 邮箱
- `phone` (string, nullable, unique): 手机号
- `password_hash` (string): 密码哈希
- `is_verified` (boolean): 是否已验证
- `avatar_id` (bigint, FK, nullable): 头像图片 ID（引用 images_customimage 表）
- `full_body_photo_id` (bigint, FK, nullable): 远景照片 ID（引用 images_customimage 表）
- `membership_level` (integer): 会员等级（1=普通，2=中级，3=高级）
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**方法**:
- `get_full_name()`: 返回客户全名（first_name + last_name），如果没有则返回 None

### 客户资料模型 (ClientProfiles)

**表名**: `client_profiles`

**字段**:
- `client_id` (UUID, PK, FK): 客户 ID（一对一关联）
- `gender` (string, nullable): 性别
- `age` (integer, nullable): 年龄
- `country` (string, nullable): 国家
- `city` (string, nullable): 城市
- `postal_code` (string, nullable): 邮编
- `income` (decimal, nullable): 收入
- `other_info` (JSON, nullable): 其他信息（JSON 格式，包含 coordinator 等）
- `created_at` (datetime): 创建时间

### 客户Token模型 (ClientToken)

**表名**: `client_tokens`

**字段**:
- `key` (string, PK): Token密钥（64字符）
- `client_id` (UUID, FK): 客户 ID（外键，级联删除）
- `created_at` (datetime): Token创建时间
- `expires_at` (datetime, nullable): Token过期时间（NULL表示永不过期，默认30天）

**索引**:
- `idx_client_tokens_client_id`: 客户ID索引
- `idx_client_tokens_expires_at`: 过期时间索引

**说明**: 用于客户API认证，每个客户可以有多个Token（支持多设备登录）

### 用户-客户关联模型 (UserClients)

**表名**: `user_clients`

**字段**:
- `id` (bigint, PK): 记录 ID
- `user_id` (integer, FK): 用户 ID
- `client_id` (UUID, FK): 客户 ID
- `assigned_at` (datetime): 分配时间
- `is_primary` (boolean): 是否为主要负责人
- `notes` (text, nullable): 备注
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`user_id`, `client_id`)

### 问卷模型 (Questionnaires)

**表名**: `questionnaires`

**字段**:
- `id` (UUID, PK): 问卷 ID
- `name` (string, unique): 问卷名称（英文）
- `cn_name` (string, nullable): 问卷中文名称
- `description` (text, nullable): 描述
- `is_active` (boolean): 是否激活
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**特殊问卷**: `name='expectation_questionnaire'` 为期望问卷

### 问卷章节模型 (QuestionnaireSections)

**表名**: `questionnaire_sections`

**字段**:
- `id` (UUID, PK): 章节 ID
- `questionnaire_id` (UUID, FK): 问卷 ID
- `key` (string): 章节键值
- `name` (string): 章节名称（英文）
- `cn_name` (string, nullable): 章节中文名称
- `order_index` (integer): 顺序索引
- `is_active` (boolean): 是否激活
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`questionnaire_id`, `key`), (`questionnaire_id`, `order_index`)

### 问题模型 (Questions)

**表名**: `questions`

**字段**:
- `id` (UUID, PK): 问题 ID
- `questionnaire_id` (UUID, FK): 问卷 ID
- `section_id` (UUID, FK): 章节 ID
- `order_index` (integer): 顺序索引
- `prompt` (text): 问题内容（中文）
- `prompt_en` (text, nullable): 问题内容（英文）
- `type` (string): 问题类型（short_text, single_choice, multi_choice, integer）
- `is_required` (boolean): 是否必填
- `placeholder` (text, nullable): 占位符提示（中文）
- `placeholder_en` (text, nullable): 占位符提示（英文）
- `config` (JSON, nullable): 配置信息（选项、范围等）
- `is_active` (boolean): 是否激活
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`section_id`, `order_index`)

**问题类型说明**:
- `short_text`: 简短文本，config 为空
- `single_choice`: 单选题，config 包含 `options` 数组
- `multi_choice`: 多选题，config 包含 `options` 数组
- `range`: 范围题，config 包含 `min` 和 `max`

### 问题选项模型 (QuestionOptions)

**表名**: `question_options`

**字段**:
- `id` (UUID, PK): 选项 ID
- `question_id` (UUID, FK): 问题 ID
- `order_index` (integer): 顺序索引
- `label` (text): 选项文本（中文）
- `label_en` (text, nullable): 选项文本（英文）
- `value` (text, nullable): 选项值
- `is_active` (boolean): 是否激活
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`question_id`, `order_index`)

### 期望问卷问题引用模型 (ExpectationQuestionReference)

**表名**: `expectation_question_references`

**字段**:
- `id` (UUID, PK): 引用 ID
- `expectation_section_id` (UUID, FK): 期望问卷章节 ID
- `referenced_question_id` (UUID, FK): 引用的原问题 ID
- `order_index` (integer): 顺序索引
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`expectation_section_id`, `order_index`)

**说明**: 期望问卷通过引用注册问卷的问题来构建，不直接创建问题。

### 客户答案模型 (ClientAnswers)

**表名**: `client_answers`

**字段**:
- `id` (UUID, PK): 答案 ID
- `client_id` (UUID, FK): 客户 ID
- `questionnaire_id` (UUID, FK): 问卷 ID
- `section_id` (UUID, FK): 章节 ID
- `question_id` (UUID, FK): 问题 ID
- `answer_type` (string): 答案类型（与问题类型相同）
- `text_value` (text, nullable): 文本答案
- `num_value` (decimal, nullable): 数字答案
- `range_min` (decimal, nullable): 范围最小值
- `range_max` (decimal, nullable): 范围最大值
- `json_value` (JSON, nullable): JSON 答案（用于选择题）
- `is_current` (boolean): 是否为当前答案
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

**唯一约束**: (`client_id`, `question_id`, `is_current`)

### 笔记模型 (Notes)

**表名**: `notes`

**字段**:
- `id` (UUID, PK): 笔记 ID
- `user_id` (integer, FK): 用户 ID（创建者）
- `client_id` (UUID, FK): 客户 ID
- `title` (text, nullable): 标题
- `content` (text, nullable): 内容
- `tags` (text, nullable): 标签
- `is_deleted` (boolean): 是否已删除（软删除）
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 更新时间

---

## 错误码说明

### HTTP 状态码

系统使用标准 HTTP 状态码：

- **200 OK**: 请求成功
- **201 Created**: 资源创建成功
- **400 Bad Request**: 请求参数错误
- **401 Unauthorized**: 未认证
- **403 Forbidden**: 无权限
- **404 Not Found**: 资源不存在
- **500 Internal Server Error**: 服务器内部错误

### 错误响应格式

**客户端 API（如问卷、期望条件等）** 统一使用以下格式，便于前端根据 `error_code` 做分支与调试：

```json
{
  "success": false,
  "error": "给用户看的简短错误说明",
  "error_code": "ERROR_CODE_大写",
  "detail": "可选，更详细的说明或调试信息",
  "field_errors": { "字段名": ["错误信息"] }
}
```

- **error_code**：前端可据此做 i18n 或逻辑分支（如 `TOKEN_EXPIRED` 跳转登录、`INVALID_WEIGHT` 高亮表单项）。
- **detail**：开发/调试时可展示，生产环境部分接口可能不返回。
- **field_errors**：校验错误时可选返回，便于在表单上标出具体字段。

其他管理端或 DRF 默认错误可能仅包含 `error` 或 `non_field_errors` 等，格式以实际响应为准。

### 常见错误场景

#### 认证错误

**401 Unauthorized** (用户认证):
```json
{
  "non_field_errors": ["无法使用提供的认证信息登录。"]
}
```

**401 Unauthorized** (客户认证):
```json
{
  "success": false,
  "error": "未提供有效的认证Token"
}
```

```json
{
  "success": false,
  "error": "Token已过期，请重新登录"
}
```

```json
{
  "success": false,
  "error": "无效的Token"
}
```

#### 权限错误

**403 Forbidden**:
```json
{
  "error": "您无权查看该客户的笔记"
}
```

```json
{
  "error": "您只能编辑自己的笔记"
}
```

#### 参数验证错误

**400 Bad Request**:
```json
{
  "success": false,
  "errors": {
    "email": ["该邮箱已被注册"],
    "phone": ["该手机号已被注册"]
  }
}
```

```json
{
  "success": false,
  "errors": {
    "email": ["邮箱或密码错误"]
  }
}
```

```json
{
  "success": false,
  "errors": {
    "email": ["账户尚未验证，请联系管理员"]
  }
}
```

```json
{
  "error": "缺少必需字段: prompt_en"
}
```

```json
{
  "error": "范围类型必须提供最小值和最大值"
}
```

```json
{
  "error": "选择题必须至少提供一个选项"
}
```

```json
{
  "error": "如果填写了占位符提示（中文），则占位符提示（英文）也必填"
}
```

#### 资源不存在

**404 Not Found**:
```json
{
  "error": "问题不存在"
}
```

```json
{
  "error": "客户不存在"
}
```

#### 业务规则错误

**400 Bad Request**:
```json
{
  "error": "只有中级会员和高级会员可以拥有负责人"
}
```

```json
{
  "error": "无法删除：该问题有 5 条相关的答案记录，请先删除相关答案"
}
```

```json
{
  "error": "该问题已被引用"
}
```

```json
{
  "error": "顺序索引 1 已被占用"
}
```

#### 服务器错误

**500 Internal Server Error**:
```json
{
  "error": "发送邮件时发生错误: SMTP连接失败"
}
```

**注意**: 在 DEBUG 模式下，错误响应可能包含更详细的堆栈信息。

---

## 业务规则说明

### 用户认证规则

1. **管理员审核**: 用户注册后需要管理员审核（`is_admin_approved=True`）才能登录
2. **Token 认证**: API 请求需要在 Header 中携带 Token
3. **用户信息访问**: 用户只能查看和修改自己的信息

### 客户认证规则

1. **注册流程**:
   - 客户注册时需要提供邮箱、密码、手机号、国家、邮编、年龄、性别
   - 邮箱和手机号必须唯一
   - 注册后账户默认未验证（`is_verified=false`），需要管理员验证后才能登录
   - 默认会员等级为普通会员（`membership_level=1`）
   - 支持上传头像和远景照片（可选），图片会自动上传到Wagtail的"Client Images" collection

2. **登录规则**:
   - 只有已验证的账户（`is_verified=true`）才能登录
   - 使用邮箱和密码登录
   - 登录成功后返回Token和客户信息
   - Token有效期为30天

3. **Token管理**:
   - 每个客户可以有多个Token（支持多设备登录）
   - Token格式：64字符的URL安全字符串
   - Token过期后需要重新登录
   - 使用方式：在HTTP Header中添加 `Authorization: Token <token_key>`

4. **密码安全**:
   - 使用Django的密码哈希机制（Argon2/PBKDF2）
   - 密码最少6个字符
   - 密码以哈希形式存储在数据库中

### 客户管理规则

1. **会员等级**:
   - 1 = 普通会员
   - 2 = 中级会员
   - 3 = 高级会员

2. **负责人分配**:
   - 只有中级会员（level=2）和高级会员（level=3）可以拥有负责人
   - 负责人必须是活跃用户（`is_active=True`）
   - 负责人信息存储在 `ClientProfiles.other_info.coordinator` 中
   - 同时会在 `user_clients` 表中创建关联记录

3. **客户筛选**:
   - 支持按会员等级、国家、城市、注册日期范围筛选
   - 国家筛选为精确匹配
   - 城市筛选支持模糊匹配（`icontains`）

### 问题管理规则

1. **问题类型**:
   - `short_text`: 简短文本，无需配置
   - `single_choice`: 单选题，需要 `config.options` 数组，每个选项需包含 `label` 和 `label_en`
   - `multi_choice`: 多选题，需要 `config.options` 数组，每个选项需包含 `label` 和 `label_en`
   - `range`: 范围题，需要 `config.min` 和 `config.max`，且 min < max

2. **问题创建规则**:
   - 必须提供中英文问题内容（`prompt` 和 `prompt_en`）
   - 如果提供占位符中文，必须同时提供占位符英文
   - 选择题的选项必须包含中英文
   - 范围题的最小值必须小于最大值

3. **问题删除规则**:
   - 如果问题有相关的答案记录（`ClientAnswers`），不能删除
   - 删除问题时会级联删除相关选项（`QuestionOptions`）

4. **问题顺序**:
   - 同一章节内的问题按 `order_index` 排序
   - 同一章节内不能有重复的 `order_index`

### 期望问卷规则

1. **问题引用**:
   - 期望问卷通过引用注册问卷的问题来构建
   - 不能重复引用同一个问题
   - 顺序索引不能重复

2. **可用问题**:
   - 只能从注册问卷（排除期望问卷本身）中选择问题
   - 问题必须是激活状态（`is_active=True`）

### 笔记管理规则

1. **权限控制**:
   - 只有客户的负责人可以查看和创建笔记
   - 只有笔记的创建者可以编辑和删除笔记

2. **笔记创建**:
   - 标题自动生成为当前日期（格式：YYYY年MM月DD日）
   - 内容不能为空

3. **软删除**:
   - 删除笔记时使用软删除（`is_deleted=True`），不物理删除记录

### 邮件发送规则

1. **收件人筛选**:
   - 优先使用 `selected_client_ids` 列表（如果提供）
   - 否则使用筛选条件（会员等级、国家、城市、日期范围）
   - 只发送给有邮箱地址的客户

2. **邮件格式**:
   - 支持 HTML 和纯文本格式
   - HTML 格式会自动生成纯文本版本作为备选

3. **发送结果**:
   - 返回成功和失败的数量
   - 失败邮箱列表最多返回 20 个

### 数据导出规则

1. **筛选条件**: 与客户列表筛选条件相同
2. **导出格式**: Excel (.xlsx)
3. **数据范围**: 导出所有符合条件的客户（不分页）

### 多语言支持

1. **问题内容**: 支持中英文（`prompt` 和 `prompt_en`）
2. **占位符**: 支持中英文（`placeholder` 和 `placeholder_en`）
3. **选项**: 支持中英文（`label` 和 `label_en`）
4. **页面内容**: Wagtail CMS 支持中英文内容

---

## 附录

### 日期时间格式

- **日期格式**: `YYYY-MM-DD`（例如：2024-01-15）
- **日期时间格式**: ISO 8601（例如：2024-01-15T10:00:00Z）

### UUID 格式

所有 UUID 字段使用标准 UUID v4 格式，例如：`550e8400-e29b-41d4-a716-446655440000`

### JSON 配置示例

**单选题配置**:
```json
{
  "options": [
    {"label": "选项1", "label_en": "Option 1"},
    {"label": "选项2", "label_en": "Option 2"},
    {"label": "选项3", "label_en": "Option 3"}
  ]
}
```

**多选题配置**: 同上

**范围题配置**:
```json
{
  "min": 0,
  "max": 100
}
```

---

**文档版本**: 1.0  
**最后更新**: 2024-01-15

