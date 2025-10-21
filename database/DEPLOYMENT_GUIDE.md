# 部署指南

## 📋 概述
本指南说明如何部署已经同步数据库的Django应用。

## 🔧 Dockerfile 修改

### 修改前：
```dockerfile
CMD ["sh", "-c", "python manage.py collectstatic --noinput && python database/fix_wagtail_migrations.py && python database/create_admin_user.py && gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --chdir=/app"]
```

### 修改后：
```dockerfile
CMD ["/app/compose/production/django/start"]
```

## 🚀 新的启动流程

### 启动脚本：`compose/production/django/start`
1. **收集静态文件**：`python manage.py collectstatic --noinput`
2. **运行迁移**：`python manage.py migrate --noinput`
3. **创建管理员用户**：`python database/create_admin_user.py`
4. **启动Gunicorn**：使用优化的配置

### 优化内容：
- ✅ 移除了 `fix_wagtail_migrations.py`（数据库已修复）
- ✅ 使用标准的 `migrate` 命令
- ✅ 添加了Gunicorn性能配置
- ✅ 更好的日志记录
- ✅ 环境变量配置支持

## 📊 Gunicorn 配置

### 环境变量：
- `GUNICORN_WORKERS`: 工作进程数（默认：2）
- `GUNICORN_WORKER_CLASS`: 工作进程类型（默认：sync）
- `GUNICORN_WORKER_CONNECTIONS`: 工作连接数（默认：1000）
- `GUNICORN_MAX_REQUESTS`: 最大请求数（默认：1000）
- `GUNICORN_MAX_REQUESTS_JITTER`: 请求抖动（默认：100）
- `GUNICORN_TIMEOUT`: 超时时间（默认：30秒）
- `GUNICORN_KEEP_ALIVE`: 保持连接时间（默认：2秒）
- `GUNICORN_LOG_LEVEL`: 日志级别（默认：info）

## 🔄 部署步骤

### 1. 构建镜像
```bash
docker build -t holy-marriage-backend .
```

### 2. 运行容器
```bash
docker run -p 8000:8000 \
  -e DATABASE_URL="your_database_url" \
  -e DJANGO_SECRET_KEY="your_secret_key" \
  holy-marriage-backend
```

### 3. Render部署
- 推送代码到Git仓库
- Render会自动检测Dockerfile
- 使用新的启动流程

## 📁 相关文件

### 数据库同步文件：
- `database/sync_to_render.py` - Render数据库同步脚本
- `database/fix_wagtail_constraints.py` - Wagtail约束修复脚本
- `database/create_admin_user.py` - 管理员用户创建脚本

### 迁移清理文件：
- `database/simple_migration_cleanup.py` - 迁移清理脚本
- `database/run_optimized_migrations.py` - 优化迁移脚本

### 部署文件：
- `Dockerfile` - 更新的Docker配置
- `compose/production/django/start` - 新的启动脚本
- `render.yaml` - Render部署配置

## ⚠️ 重要提醒

1. **数据库已同步**：不需要运行Wagtail修复脚本
2. **迁移已优化**：使用标准Django迁移命令
3. **性能优化**：Gunicorn配置已优化
4. **日志改进**：更好的错误日志和访问日志

## 🧪 测试部署

### 本地测试：
```bash
# 构建镜像
docker build -t holy-marriage-backend .

# 运行容器
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:port/db" \
  -e DJANGO_SECRET_KEY="test-secret-key" \
  holy-marriage-backend
```

### 验证功能：
1. 访问应用首页
2. 测试Wagtail CMS功能
3. 检查管理员用户创建
4. 验证数据库连接

## 📞 故障排除

### 常见问题：
1. **数据库连接失败**：检查DATABASE_URL环境变量
2. **静态文件404**：确保collectstatic成功运行
3. **迁移失败**：检查数据库权限和连接
4. **管理员用户创建失败**：检查用户表结构

### 日志查看：
```bash
# 查看容器日志
docker logs <container_id>

# 查看Gunicorn日志
docker exec <container_id> tail -f /var/log/gunicorn.log
```
