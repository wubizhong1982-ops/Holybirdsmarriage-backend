# 数据库同步操作指南

## 📋 概述
本指南说明如何将本地Docker中的成熟数据库同步到生产环境。

## 📁 已导出的备份文件
- **SQL格式**: `local_database_backup_20251021_153330.sql` (596KB)
- **自定义格式**: `local_database_backup_20251021_153334.dump` (669KB)

## 🚀 同步步骤

### 步骤1: 传输备份文件到生产服务器
```bash
# 使用SCP传输文件
scp database/local_database_backup_20251021_153330.sql user@production-server:/tmp/
scp database/local_database_backup_20251021_153334.dump user@production-server:/tmp/

# 或者使用其他文件传输工具（如WinSCP、FileZilla等）
```

### 步骤2: 在生产服务器上恢复数据库

#### 方法A: 使用SQL格式恢复（推荐）
```bash
# 进入项目目录
cd /path/to/holy_marriage_backend

# 恢复数据库
docker exec -i holy_marriage_backend_production_postgres psql -U debug -d holy_marriage_backend < /tmp/local_database_backup_20251021_153330.sql
```

#### 方法B: 使用自定义格式恢复（更高效）
```bash
# 进入项目目录
cd /path/to/holy_marriage_backend

# 恢复数据库
docker exec -i holy_marriage_backend_production_postgres pg_restore -U debug -d holy_marriage_backend --clean --if-exists < /tmp/local_database_backup_20251021_153334.dump
```

### 步骤3: 验证同步结果
```bash
# 检查迁移状态
docker exec holy_marriage_backend_production_django python manage.py showmigrations

# 检查数据库连接
docker exec holy_marriage_backend_production_django python manage.py dbshell

# 检查关键表是否存在
docker exec holy_marriage_backend_production_django python -c "
from django.db import connection
cursor = connection.cursor()
cursor.execute(\"SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;\")
tables = cursor.fetchall()
print('数据库表数量:', len(tables))
for table in tables[:10]:  # 显示前10个表
    print(f'  - {table[0]}')
"
```

## ⚠️ 重要注意事项

### 备份前检查
1. **确认生产数据库已备份**
   ```bash
   # 备份当前生产数据库
   docker exec holy_marriage_backend_production_postgres pg_dump -U debug -d holy_marriage_backend > /tmp/production_backup_$(date +%Y%m%d_%H%M%S).sql
   ```

2. **确认容器状态**
   ```bash
   # 检查生产PostgreSQL容器是否运行
   docker ps --filter name=holy_marriage_backend_production_postgres
   ```

### 恢复后检查
1. **验证数据完整性**
   ```bash
   # 检查用户数量
   docker exec holy_marriage_backend_production_django python -c "
   from django.contrib.auth.models import User
   print(f'用户数量: {User.objects.count()}')
   "
   
   # 检查业务数据
   docker exec holy_marriage_backend_production_django python -c "
   from holy_marriage_backend.business.models import *
   print(f'活动数量: {Activity.objects.count()}')
   print(f'员工数量: {Employee.objects.count()}')
   "
   ```

2. **重启相关服务**
   ```bash
   # 重启Django应用
   docker-compose -f docker-compose.production.yml restart django
   
   # 检查服务状态
   docker-compose -f docker-compose.production.yml ps
   ```

## 🔧 故障排除

### 常见问题

1. **权限错误**
   ```bash
   # 确保文件权限正确
   chmod 644 /tmp/local_database_backup_*.sql
   chmod 644 /tmp/local_database_backup_*.dump
   ```

2. **容器未运行**
   ```bash
   # 启动生产环境
   docker-compose -f docker-compose.production.yml up -d
   ```

3. **数据库连接失败**
   ```bash
   # 检查数据库配置
   docker exec holy_marriage_backend_production_django python -c "
   from django.conf import settings
   print('数据库配置:', settings.DATABASES['default'])
   "
   ```

4. **迁移状态不一致**
   ```bash
   # 重置迁移状态（谨慎使用）
   docker exec holy_marriage_backend_production_django python database/fix_wagtail_migrations.py
   ```

## 📞 支持
如果遇到问题，请检查：
1. Docker容器状态
2. 数据库连接配置
3. 文件权限
4. 网络连接

## 📝 记录
- 导出时间: 2025-10-21 15:33
- 导出大小: SQL格式 596KB, 自定义格式 669KB
- 源数据库: HolyMarriage (本地Docker)
- 目标数据库: holy_marriage_backend (生产环境)
