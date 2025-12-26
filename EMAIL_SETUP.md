# 邮件发送功能配置说明

## SMTP 设置说明

SMTP（Simple Mail Transfer Protocol）是用于发送邮件的协议。要使用邮件发送功能，您需要配置SMTP服务器信息。

### 配置步骤

#### 1. 环境变量配置

在项目的 `.env` 文件中添加以下配置（或设置系统环境变量）：

```bash
# SMTP服务器配置
EMAIL_HOST=smtp.gmail.com          # SMTP服务器地址
EMAIL_PORT=587                     # SMTP端口（通常587或465）
EMAIL_USE_TLS=True                 # 是否使用TLS加密
EMAIL_HOST_USER=your-email@gmail.com  # 发送邮件的邮箱账号
EMAIL_HOST_PASSWORD=your-app-password  # 邮箱密码或应用专用密码

# 发件人信息
DJANGO_DEFAULT_FROM_EMAIL=your-email@gmail.com
DJANGO_SERVER_EMAIL=your-email@gmail.com
```

#### 2. 常用邮件服务商配置

##### Gmail 配置
```bash
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password  # 需要使用应用专用密码，不是普通密码
```

**注意**：Gmail需要使用"应用专用密码"，而不是普通密码。设置步骤：
1. 登录Google账号
2. 进入"安全性"设置
3. 启用"两步验证"
4. 生成"应用专用密码"
5. 使用生成的密码作为 `EMAIL_HOST_PASSWORD`

##### Outlook/Hotmail 配置
```bash
EMAIL_HOST=smtp-mail.outlook.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@outlook.com
EMAIL_HOST_PASSWORD=your-password
```

##### QQ邮箱配置
```bash
EMAIL_HOST=smtp.qq.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@qq.com
EMAIL_HOST_PASSWORD=your-authorization-code  # 需要使用授权码，不是普通密码
```

**注意**：QQ邮箱需要使用"授权码"，设置步骤：
1. 登录QQ邮箱
2. 进入"设置" -> "账户"
3. 开启"POP3/SMTP服务"
4. 生成"授权码"
5. 使用授权码作为 `EMAIL_HOST_PASSWORD`

##### 163邮箱配置
```bash
EMAIL_HOST=smtp.163.com
EMAIL_PORT=465
EMAIL_USE_TLS=False
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your-email@163.com
EMAIL_HOST_PASSWORD=your-authorization-code  # 需要使用授权码
```

#### 3. 其他邮件服务商

如果您使用其他邮件服务商（如SendGrid、Mailgun等），请参考其官方文档获取SMTP配置信息。

### 功能说明

#### 群发邮件功能

1. **访问邮件编辑页面**
   - 在首页点击"群发邮件"按钮
   - 或直接访问：`/business/email/compose/`

2. **编辑邮件内容**
   - 使用富文本编辑器编辑邮件内容
   - 支持格式化文本、插入链接、图片等

3. **筛选收件人**
   - 支持按会员等级筛选
   - 支持按国家/城市筛选
   - 支持按注册日期范围筛选
   - 点击"预览收件人"查看符合条件的客户列表

4. **发送邮件**
   - 填写邮件主题和内容
   - 设置筛选条件
   - 点击"发送邮件"按钮
   - 系统会显示发送结果（成功/失败数量）

### 注意事项

1. **邮件发送限制**
   - 不同邮件服务商对每日发送数量有限制
   - Gmail免费版：每日最多500封
   - 建议使用专业的邮件服务商（如SendGrid、Mailgun）用于大量发送

2. **安全性**
   - 不要在代码中硬编码邮箱密码
   - 使用环境变量存储敏感信息
   - 定期更换密码或授权码

3. **测试建议**
   - 首次配置后，先发送测试邮件给自己
   - 确认邮件能正常发送和接收
   - 检查邮件格式是否正确

### 故障排查

1. **无法发送邮件**
   - 检查SMTP配置是否正确
   - 确认邮箱账号和密码/授权码是否正确
   - 检查网络连接是否正常
   - 查看Django日志获取详细错误信息

2. **邮件发送失败**
   - 检查收件人邮箱地址是否有效
   - 确认发件人邮箱是否被限制
   - 查看错误日志了解具体原因

3. **邮件进入垃圾箱**
   - 确保发件人邮箱已验证
   - 避免使用敏感词汇
   - 考虑使用专业的邮件服务商

### 技术支持

如有问题，请查看Django日志或联系技术支持。





