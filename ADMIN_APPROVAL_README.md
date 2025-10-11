# 管理员验证用户注册功能

## 功能概述

本系统实现了管理员手动验证新用户注册的功能。新用户注册后需要管理员在admin panel手动验证通过才能登录。

## 主要特性

1. **新用户注册**: 用户注册时默认 `is_admin_approved=False`
2. **管理员验证**: 管理员可以在Django admin界面中批准或拒绝用户
3. **登录控制**: 只有被管理员验证通过的用户才能登录
4. **自动设置权限**: 管理员验证通过时自动设置 `is_staff=True`
5. **禁用邮箱验证**: 不需要邮箱验证，完全依赖管理员验证

## 实现细节

### 1. 用户模型修改

在 `User` 模型中添加了 `is_admin_approved` 字段：

```python
is_admin_approved = models.BooleanField(
    _("Admin Approved"), 
    default=False,
    help_text=_("Designates whether this user has been approved by an admin to login.")
)
```

### 2. 用户创建流程

修改了 `AccountAdapter.save_user()` 方法，确保新注册用户默认 `is_admin_approved=False`。

### 3. 认证后端

创建了自定义认证后端 `AdminApprovalBackend`，只有 `is_admin_approved=True` 的用户才能通过认证。

### 4. Django Admin界面

在用户管理界面添加了：
- `is_admin_approved` 字段显示
- 批量批准用户操作
- 批量拒绝用户操作
- 相关筛选和搜索功能

### 5. 设置配置

- 禁用邮箱验证：`ACCOUNT_EMAIL_VERIFICATION = "none"`
- 添加自定义认证后端到 `AUTHENTICATION_BACKENDS`

## 使用方法

### 管理员操作

1. 登录Django admin界面
2. 进入 "Users" 部分
3. 查看待批准的用户（`is_admin_approved=False`）
4. 选择用户并点击 "Approve selected users" 操作
5. 用户现在可以登录系统

### 用户注册流程

1. 用户访问注册页面
2. 填写邮箱和密码
3. 提交注册表单
4. 用户账户创建，但 `is_admin_approved=False`
5. 用户无法登录，直到管理员批准

## 测试

运行测试命令验证功能：

```bash
python manage.py test_admin_approval
```

## 数据库迁移

运行以下命令应用数据库更改：

```bash
python manage.py migrate users
```

## 注意事项

- 管理员验证通过的用户会自动获得 `is_staff=True` 权限
- 被拒绝的用户 `is_staff` 会被设置为 `False`
- 系统完全依赖管理员验证，不进行邮箱验证
- 建议定期检查待批准的用户列表
