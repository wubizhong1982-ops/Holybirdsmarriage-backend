# Render Cron Jobs 部署指南

## 📋 概述

本项目使用 Render 的 Cron Jobs 功能来实现每日自动发送邮件，替代了之前的 Celery Beat 方案。

### ⚙️ Settings 配置说明

Cron Job 使用专门的 `config.settings.cron` 设置文件，而不是 `config.settings.production`。原因如下：

- **Cron Job 不需要 R2 存储**：Cron Job 只执行邮件发送等任务，不需要处理文件上传，因此不需要 Cloudflare R2 存储配置
- **避免环境变量依赖**：使用 `config.settings.cron` 后，Cron Job 不需要设置任何 R2 相关的环境变量（`R2_BUCKET_NAME`、`R2_ENDPOINT_URL` 等）
- **更清晰的配置分离**：Web 服务和 Cron Job 使用不同的设置文件，配置更加清晰和独立

`config.settings.cron` 继承自 `config.settings.production`，但覆盖了存储相关的配置，使用简单的文件系统存储（实际上 Cron Job 不会使用文件存储）。

## 🚀 部署步骤

### 方法一：使用 render.yaml（推荐）

如果您已经配置了 `render.yaml` 文件，Render 会自动识别并创建 Cron Job 服务。

#### 1. 确保 render.yaml 配置正确

检查 `render.yaml` 文件中是否包含以下 Cron Job 配置：

```yaml
services:
  # ... 其他服务配置 ...
  
  # 每日邮件发送定时任务（使用 Cron Job）
  - type: cron
    name: daily-email-cron
    schedule: "0 9 * * *"  # 每天上午9点执行（UTC时间）
    dockerfilePath: ./Dockerfile
    envVars:
      - key: DJANGO_SETTINGS_MODULE
        value: config.settings.cron
      - key: DATABASE_URL
        fromDatabase:
          name: holy-marriage-db
          property: connectionString
      - key: EMAIL_HOST
        value: smtp.gmail.com
      - key: EMAIL_PORT
        value: "587"
      - key: EMAIL_USE_TLS
        value: "True"
      - key: EMAIL_HOST_USER
        sync: false  # 需要在 Render Dashboard 中手动设置
      - key: EMAIL_HOST_PASSWORD
        sync: false  # 需要在 Render Dashboard 中手动设置
    command: sh -c "python manage.py send_daily_emails"
```

#### 2. 推送代码到 Git 仓库

```bash
git add render.yaml
git commit -m "Add Cron Job configuration for daily emails"
git push
```

#### 3. 在 Render Dashboard 中设置环境变量

1. 登录 [Render Dashboard](https://dashboard.render.com/)
2. 找到您的项目
3. 点击 "Cron Jobs" 或找到名为 `daily-email-cron` 的服务
4. 进入 "Environment" 标签页
5. 添加以下环境变量：
   - `EMAIL_HOST_USER`: 您的 Gmail 邮箱（例如：`your-email@gmail.com`）
   - `EMAIL_HOST_PASSWORD`: 您的 Gmail 应用专用密码（16位，无空格）

### 方法二：通过 Render Dashboard 手动创建

如果您的项目没有使用 `render.yaml`，可以通过 Dashboard 手动创建：

#### 1. 创建新的 Cron Job

1. 登录 [Render Dashboard](https://dashboard.render.com/)
2. 点击 "New +" 按钮
3. 选择 "Cron Job"

#### 2. 配置 Cron Job

- **Name**: `daily-email-cron`
- **Schedule**: `0 9 * * *`（每天 UTC 时间 9 点 = 中国时间 17:00 晚上5点）
- **Dockerfile Path**: `./Dockerfile`
- **Docker Command**: 留空（使用 Dockerfile 中的默认 CMD，通过 CRON_COMMAND 环境变量控制）

#### 3. 设置环境变量

在 "Environment Variables" 部分添加：

| Key | Value |
|-----|-------|
| `CRON_COMMAND` | `python manage.py send_daily_emails` |
| `DJANGO_SETTINGS_MODULE` | `config.settings.cron` |
| `DATABASE_URL` | （从数据库服务自动获取） |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `True` |
| `EMAIL_HOST_USER` | 您的 Gmail 邮箱 |
| `EMAIL_HOST_PASSWORD` | 您的 Gmail 应用专用密码 |
| `DJANGO_DEFAULT_FROM_EMAIL` | 您的 Gmail 邮箱 |
| `DJANGO_SERVER_EMAIL` | 您的 Gmail 邮箱 |

**重要说明**：
- `CRON_COMMAND` 环境变量用于指定要执行的命令
- Dockerfile 会自动检测 `CRON_COMMAND` 环境变量，如果设置了就执行该命令，否则执行 Web 服务启动流程
- `DJANGO_SETTINGS_MODULE` 设置为 `config.settings.cron`，这是专门为 Cron Job 创建的设置文件，不需要 R2 存储配置，避免需要设置 R2 相关的环境变量

#### 4. 连接数据库

- 在 "Database" 部分，选择您的 PostgreSQL 数据库服务

#### 5. 部署

- 点击 "Create Cron Job"
- Render 会自动构建并部署

## ⏰ Cron 时间表达式

Render 使用标准的 cron 表达式格式：`分钟 小时 日 月 星期`

### 常用示例

| 表达式 | 说明 |
|--------|------|
| `0 9 * * *` | 每天上午 9:00（UTC） |
| `0 0 * * *` | 每天午夜 00:00（UTC） |
| `0 9 * * 1` | 每周一上午 9:00（UTC） |
| `0 */6 * * *` | 每 6 小时执行一次 |
| `30 2 * * *` | 每天凌晨 2:30（UTC） |

### 时区说明

⚠️ **重要**：Render 的 Cron Jobs 使用 **UTC 时间**。

如果您想在中国时间（UTC+8）的上午 9 点执行，需要设置为：
- 中国时间 09:00 = UTC 时间 01:00
- 所以应该设置为：`0 1 * * *`

## 🔍 验证部署

### 1. 检查 Cron Job 状态

在 Render Dashboard 中：
- 进入 Cron Job 服务页面
- 查看 "Events" 标签页，确认任务已按计划执行
- 查看 "Logs" 标签页，查看执行日志

### 2. 手动触发测试

您可以通过以下方式测试：

#### 方法 A：在 Render Dashboard 中手动触发

1. 进入 Cron Job 服务页面
2. 点击 "Manual Deploy" 或 "Trigger Deploy"
3. 查看日志确认执行结果

#### 方法 B：通过 Render Shell 测试

1. 在 Render Dashboard 中，找到您的 Web 服务
2. 点击 "Shell" 标签页
3. 运行命令：
   ```bash
   python manage.py send_daily_emails --test
   ```

### 3. 查看执行日志

在 Render Dashboard 中：
- 进入 Cron Job 服务页面
- 点击 "Logs" 标签页
- 查看最近的执行日志，应该看到类似以下输出：

```
邮件发送完成
成功: X 封
失败: 0 封
总计: X 封
```

## 🐛 故障排查

### 问题 1：Cron Job 没有执行

**检查项**：
1. 确认 Cron Job 服务状态为 "Active"
2. 检查 `schedule` 表达式是否正确
3. 查看 "Events" 标签页，确认是否有错误

### 问题 2：邮件发送失败

**检查项**：
1. 确认环境变量 `EMAIL_HOST_USER` 和 `EMAIL_HOST_PASSWORD` 已正确设置
2. 确认 Gmail 应用专用密码格式正确（无空格）
3. 查看日志中的详细错误信息

### 问题 3：命令执行失败

**检查项**：
1. 确认 Dockerfile 构建成功
2. 确认命令格式正确：`sh -c "python manage.py send_daily_emails"`
3. 确认管理命令文件存在：`holy_marriage_backend/pages/management/commands/send_daily_emails.py`

### 问题 4：数据库连接失败

**检查项**：
1. 确认 `DATABASE_URL` 环境变量已正确设置
2. 确认数据库服务状态为 "Active"
3. 确认 Cron Job 服务已连接到数据库

## 📝 注意事项

1. **免费计划限制**：
   - Render 免费计划的 Cron Jobs 有执行时间限制
   - 如果邮件发送时间较长，可能需要升级到付费计划

2. **时区设置**：
   - 记住 Render 使用 UTC 时间
   - 根据您的时区调整 `schedule` 表达式

3. **环境变量同步**：
   - 如果使用 `render.yaml`，某些环境变量（如 `EMAIL_HOST_USER`）需要手动在 Dashboard 中设置
   - 标记为 `sync: false` 的变量不会自动同步

4. **日志保留**：
   - Render 免费计划的日志保留时间有限
   - 建议定期检查日志，或升级到付费计划获得更长的日志保留期

## 🔗 相关资源

- [Render Cron Jobs 文档](https://render.com/docs/cron-jobs)
- [Cron 表达式生成器](https://crontab.guru/)
- [Gmail 应用专用密码设置指南](EMAIL_SETUP.md)





