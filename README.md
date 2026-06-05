# 🎯 Holy Birds Marriage Backend 项目运行笔记

## 📋 项目概述

**Holy Birds Marriage Backend** 是一个基于 Django 的现代化 Web 后端项目，使用 Docker 容器化部署，包含完整的用户认证、API 接口、异步任务处理等功能。

### 🛠️ 技术栈
- **后端框架**: Django 5.2.6
- **数据库**: PostgreSQL 17
- **缓存**: Redis 6
- **任务队列**: Celery 5.5.3
- **容器化**: Docker + Docker Compose
- **API**: Django REST Framework
- **认证**: django-allauth
- **搭建模块化页面**基于wagtail系统生成自定义的模块化页面

## 🚀 快速启动指南

### 1. 环境准备

确保你的电脑已安装：
- **Docker Desktop** 
- **Git** 

### 2. 项目启动

```bash
# 1. 进入项目目录
cd C:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend

# 2. 启动所有服务
docker-compose -f docker-compose.local.yml up -d

# 3. 查看服务状态
docker-compose -f docker-compose.local.yml ps
```

### 3. 访问应用

启动成功后，可以访问：
- **主应用**: http://localhost:8000
- **管理后台**: http://localhost:8000/admin/
- **API文档**: http://localhost:8000/api/schema/swagger-ui/
- **Celery监控**: http://localhost:5555
- **邮件测试**: http://localhost:8025

## 📁 项目结构详解

```
holy_marriage_backend/
├── 📁 config/                    # Django 配置目录
│   ├── settings/                 # 不同环境的配置文件
│   │   ├── base.py              # 基础配置
│   │   ├── local.py             # 本地开发配置
│   │   └── production.py        # 生产环境配置
│   ├── urls.py                  # 主 URL 配置
│   └── wsgi.py                  # WSGI 配置
├── 📁 holy_marriage_backend/     # 主应用目录
│   ├── 📁 users/                # 用户管理应用
│   │   ├── models.py            # 用户数据模型
│   │   ├── views.py             # 视图函数
│   │   ├── api/                 # API 接口
│   │   └── tests/               # 测试文件
│   ├── 📁 static/               # 静态文件 (CSS, JS, 图片)
│   ├── 📁 templates/            # HTML 模板
│   └── 📁 contrib/              # 贡献模块
├── 📁 compose/                  # Docker 配置
│   ├── local/                   # 本地开发 Docker 配置
│   └── production/              # 生产环境 Docker 配置
├── 📁 .envs/                    # 环境变量配置
│   ├── .local/                  # 本地环境变量
│   └── .production/             # 生产环境变量
├── docker-compose.local.yml     # 本地开发 Docker Compose 配置
├── pyproject.toml              # Python 项目配置和依赖
└── manage.py                   # Django 管理脚本
```

📋 访问地址
主网站: http://localhost:8000
Django Admin: http://localhost:8000/admin/
Wagtail CMS管理: http://localhost:8000/cms/
API文档: http://localhost:8000/api/schema/swagger-ui/
业务API: http://localhost:8000/api/business/
用户API: http://localhost:8000/api/users/
页面API: http://localhost:8000/api/pages/
  - 首页API: http://localhost:8000/api/pages/homepage/
  - 活动页面API: http://localhost:8000/api/pages/activities/
  - 静态页面API: http://localhost:8000/api/pages/static-pages/
  - 内容模块API: http://localhost:8000/api/pages/content-modules/

📄 页面访问路径
- 首页: http://localhost:8000/
- 关于页面: http://localhost:8000/about/
- Wagtail页面: http://localhost:8000/[页面slug]/
  - 活动页面: http://localhost:8000/activities/[活动slug]/
  - 静态页面: http://localhost:8000/[静态页面slug]/


管理员登录信息
用户名: globalyy2020@gmail.com
密码: admin123
登录地址: http://localhost:8000/admin/

## 🔧 常用命令

### Docker 相关命令

```bash
# 启动所有服务
docker-compose -f docker-compose.local.yml up -d

# 停止所有服务
docker-compose -f docker-compose.local.yml down

# 重启特定服务
docker-compose -f docker-compose.local.yml restart django

# 查看服务日志
docker-compose -f docker-compose.local.yml logs django

# 查看所有服务状态
docker-compose -f docker-compose.local.yml ps

# 重新构建镜像
docker-compose -f docker-compose.local.yml build
```

### Django 管理命令

```bash
# 创建超级用户
docker-compose -f docker-compose.local.yml exec django python manage.py createsuperuser

# 运行数据库迁移
docker-compose -f docker-compose.local.yml exec django python manage.py migrate

# 收集静态文件
docker-compose -f docker-compose.local.yml exec django python manage.py collectstatic

# 进入 Django shell
docker-compose -f docker-compose.local.yml exec django python manage.py shell

# 重启
docker-compose -f docker-compose.local.yml restart django
```

### 项目特点

1. **用户认证系统** - 支持邮箱注册/登录
2. **RESTful API** - 完整的API接口
3. **异步任务** - Celery任务队列
4. **邮件服务** - 集成Mailpit测试邮件
5. **代码质量** - 集成Ruff、mypy等工具
6. **容器化** - 完整的Docker支持，包含热重载的本地开发环境
7. **规范的初始化项目模版** 使用cookiecutter Django搭建的规范后端项目模版


   **参考文档**
   - Django 官方文档: https://docs.djangoproject.com/
   - Docker 官方文档: https://docs.docker.com/

## 🔄 开发工作流

1. **启动开发环境**
   ```bash
   docker-compose -f docker-compose.local.yml up -d
   ```

2. **修改代码**
   - 在本地编辑器中修改代码
   - 文件会自动同步到容器中

3. **测试功能**
   - 访问 http://localhost:8000 查看效果
   - 使用 API 文档测试接口

4. **停止服务**
   ```bash
   docker-compose -f docker-compose.local.yml down
   ```

## 问卷题目与客户资料同步（`questions.config.profile_field`）

注册问卷中部分题目（如年收入、年龄）与客户表 `client_profiles` 中的 `income`、`age` 对应。客户在提交章节答案（`POST .../clients/answers/submit/`）时，若该题在 **`questions.config` JSON** 中配置了 **`profile_field`**，后端会把本题答案写入资料表，便于列表筛选与展示与问卷保持一致。

### 约定格式

在题目行的 **`config`** 对象中增加字符串字段 **`profile_field`**（与现有 `min`、`max`、`unit`、`options` 等并列），取值仅支持：

| `profile_field` | 题目类型建议 | 写入字段 | 说明 |
|-----------------|-------------|----------|------|
| `income` | `integer` | `client_profiles.income` | 使用本题 `num_value`，转为 `Decimal` |
| `age` | `integer` | `client_profiles.age` | 使用本题 `num_value` 四舍五入为整数；先按 `config.min` / `config.max`（若存在）裁剪，再限制在 **1～150** |

未设置 `profile_field` 或取值不在上表时，不会同步。当前仅 **`integer`** 题型会参与同步；其它类型即使写了 `profile_field` 也会被忽略。

清空本题答案（`num_value` 为空）时，会将对应资料字段置为 **`NULL`**（若已有 `client_profiles` 行）。

### 数据迁移与手工维护

- 首次部署可在业务库执行 **`python manage.py migrate`**，其中 **`business.0008_questions_profile_field_config`** 会为默认环境下的年收入、年龄题目合并写入 `profile_field`（见迁移及 `database/add_questions_profile_field_config.sql`）。
- 若生产库中题目的 **UUID 与迁移中不一致**（例如重新导入问卷），请在后台或 SQL 中对该题 `config` 手工合并 `"profile_field": "income"` 或 `"age"`，无需改后端代码。
- 更换新题承载「年收入」或「年龄」时，只需在新题的 `config` 上设置对应的 `profile_field` 即可。

## 🔗 相关链接

- [Django 官方文档](https://docs.djangoproject.com/)
- [Docker 官方文档](https://docs.docker.com/)
- [Django REST Framework 文档](https://www.django-rest-framework.org/)
- [Celery 文档](https://docs.celeryq.dev/)