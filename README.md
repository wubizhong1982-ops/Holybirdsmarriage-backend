# 🎯 Holy Marriage Backend 项目运行笔记

## 📋 项目概述

**Holy Marriage Backend** 是一个基于 Django 的现代化 Web 后端项目，使用 Docker 容器化部署，包含完整的用户认证、API 接口、异步任务处理等功能。

### 🛠️ 技术栈
- **后端框架**: Django 5.2.6
- **数据库**: PostgreSQL 17
- **缓存**: Redis 6
- **任务队列**: Celery 5.5.3
- **容器化**: Docker + Docker Compose
- **API**: Django REST Framework
- **认证**: django-allauth

## 🚀 快速启动指南

### 1. 环境准备

确保你的电脑已安装：
- **Docker Desktop** (必须)
- **Git** (用于版本控制)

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
```

## 🐛 常见问题解决

### 1. psycopg2 编译错误
**问题**: 在 Windows 上安装 psycopg2-binary 时出现编译错误
**解决**: 使用 Docker 容器化环境，避免本地编译问题

### 2. 环境变量未加载
**问题**: 容器启动时提示环境变量未定义
**解决**: 确保 `.envs/.local/.django` 文件包含所有必需的环境变量

### 3. 时区设置错误
**问题**: Django 启动时提示时区设置不正确
**解决**: 将 `TIME_ZONE = "UTC-7"` 改为 `TIME_ZONE = "America/Edmonton"`

### 4. 数据库连接失败
**问题**: Django 无法连接到 PostgreSQL
**解决**: 确保 PostgreSQL 容器正常启动，环境变量正确配置

## 📚 学习建议

### 对于初学者：

1. **先理解项目结构**
   - 熟悉 Django 的 MVT (Model-View-Template) 架构
   - 了解 Docker 容器化的概念

2. **从简单功能开始**
   - 先查看现有的用户管理功能
   - 学习 Django 的模型定义和视图编写

3. **实践操作**
   - 尝试创建新的 API 接口
   - 学习使用 Django Admin 管理数据

4. **参考文档**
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

## 📝 下一步学习

1. **创建第一个 API 接口**
2. **学习 Django 模型设计**
3. **了解 Celery 异步任务**
4. **学习用户认证系统**
5. **掌握数据库操作**

## 🎉 项目特色功能

1. **用户认证系统** - 支持邮箱注册/登录
2. **RESTful API** - 完整的API接口
3. **异步任务** - Celery任务队列
4. **邮件服务** - 集成Mailpit测试邮件
5. **代码质量** - 集成Ruff、mypy等工具
6. **容器化** - 完整的Docker支持

---

### Docker

## 🔗 相关链接

- [Django 官方文档](https://docs.djangoproject.com/)
- [Docker 官方文档](https://docs.docker.com/)
- [Django REST Framework 文档](https://www.django-rest-framework.org/)
- [Celery 文档](https://docs.celeryq.dev/)