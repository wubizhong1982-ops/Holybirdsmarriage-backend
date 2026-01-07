# ruff: noqa: E501
"""Cron Job 专用设置文件 - 继承 production 但不需要 R2 存储配置"""
from .production import *  # noqa: F403
from .production import INSTALLED_APPS
from .base import APPS_DIR

# STATIC & MEDIA
# ------------------------
# Cron Job 不需要 R2 存储，使用简单的文件系统存储
# 注意：Cron Job 实际上不会使用文件存储，但需要定义这些配置以避免错误

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# 使用默认的媒体文件配置（从 base.py 继承）
# MEDIA_ROOT 和 MEDIA_URL 已经在 base.py 中定义，这里不需要重新设置
# 如果需要，可以显式设置：
# MEDIA_ROOT = str(APPS_DIR / "media")
# MEDIA_URL = "/media/"

# 移除 storages app（Cron Job 不需要）
# 注意：如果 production.py 中已经添加了 storages，我们需要移除它
if "storages" in INSTALLED_APPS:
    INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "storages"]

# 禁用 AWS S3 相关配置（Cron Job 不需要）
AWS_S3_FILE_OVERWRITE = False



