# ruff: noqa: E501
import dj_database_url
from .base import *  # noqa: F403
from .base import DATABASES
from .base import INSTALLED_APPS
from .base import SPECTACULAR_SETTINGS
from .base import env

# GENERAL
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#secret-key
SECRET_KEY = env("DJANGO_SECRET_KEY")
# https://docs.djangoproject.com/en/dev/ref/settings/#debug
DEBUG = env.bool("DJANGO_DEBUG", default=True)
# https://docs.djangoproject.com/en/dev/ref/settings/#allowed-hosts
# 直接设置ALLOWED_HOSTS，确保包含所有必要的域名
ALLOWED_HOSTS = [
    "holy-birds-backend.onrender.com",
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    ".onrender.com",  # 支持所有onrender.com子域名
]

# 如果环境变量中有额外的域名，也添加进去
env_allowed_hosts = env.list("DJANGO_ALLOWED_HOSTS", default=[])
if env_allowed_hosts:
    ALLOWED_HOSTS.extend(env_allowed_hosts)
    # 去重
    ALLOWED_HOSTS = list(set(ALLOWED_HOSTS))

# 调试信息：记录ALLOWED_HOSTS设置
import logging
logger = logging.getLogger(__name__)
logger.info(f"Environment DJANGO_ALLOWED_HOSTS: {env('DJANGO_ALLOWED_HOSTS', default='NOT_SET')}")
logger.info(f"Final ALLOWED_HOSTS set to: {ALLOWED_HOSTS}")
logger.info(f"ALLOWED_HOSTS type: {type(ALLOWED_HOSTS)}")
logger.info(f"ALLOWED_HOSTS length: {len(ALLOWED_HOSTS)}")

# 确保holy-birds-backend.onrender.com在ALLOWED_HOSTS中
if "holy-birds-backend.onrender.com" in ALLOWED_HOSTS:
    logger.info("✅ holy-birds-backend.onrender.com is in ALLOWED_HOSTS")
else:
    logger.error("❌ holy-birds-backend.onrender.com is NOT in ALLOWED_HOSTS")

# DATABASES
# ------------------------------------------------------------------------------
# 支持Render数据库配置
if env("DATABASE_URL", default=None):
    # 使用DATABASE_URL环境变量（Render推荐方式）
    DATABASES = {
        "default": dj_database_url.parse(
            env("DATABASE_URL"),
            conn_max_age=env.int("CONN_MAX_AGE", default=60),
            conn_health_checks=True,
        )
    }
else:
    # 使用单独的数据库环境变量，提供默认值
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("POSTGRES_DB", default="holy_marriage_backend"),
            "USER": env("POSTGRES_USER", default="postgres"),
            "PASSWORD": env("POSTGRES_PASSWORD", default="password"),
            "HOST": env("POSTGRES_HOST", default="localhost"),
            "PORT": env("POSTGRES_PORT", default="5432"),
            "CONN_MAX_AGE": env.int("CONN_MAX_AGE", default=60),
        }
    }

# CACHES
# ------------------------------------------------------------------------------
# CACHES = {
#     "default": {
#         "BACKEND": "django_redis.cache.RedisCache",
#         "LOCATION": REDIS_URL,
#         "OPTIONS": {
#             "CLIENT_CLASS": "django_redis.client.DefaultClient",
#             # Mimicking memcache behavior.
#             # https://github.com/jazzband/django-redis#memcached-exceptions-behavior
#             "IGNORE_EXCEPTIONS": True,
#         },
#     },
# }

# SECURITY
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#secure-proxy-ssl-header
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# https://docs.djangoproject.com/en/dev/ref/settings/#secure-ssl-redirect
SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
# https://docs.djangoproject.com/en/dev/ref/settings/#session-cookie-secure
SESSION_COOKIE_SECURE = True
# https://docs.djangoproject.com/en/dev/ref/settings/#session-cookie-name
SESSION_COOKIE_NAME = "__Secure-sessionid"
# https://docs.djangoproject.com/en/dev/ref/settings/#csrf-cookie-secure
CSRF_COOKIE_SECURE = True
# https://docs.djangoproject.com/en/dev/ref/settings/#csrf-cookie-name
CSRF_COOKIE_NAME = "__Secure-csrftoken"
# https://docs.djangoproject.com/en/dev/topics/security/#ssl-https
# https://docs.djangoproject.com/en/dev/ref/settings/#secure-hsts-seconds
# TODO: set this to 60 seconds first and then to 518400 once you prove the former works
SECURE_HSTS_SECONDS = 60
# https://docs.djangoproject.com/en/dev/ref/settings/#secure-hsts-include-subdomains
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(
    "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=True,
)
# https://docs.djangoproject.com/en/dev/ref/settings/#secure-hsts-preload
SECURE_HSTS_PRELOAD = env.bool("DJANGO_SECURE_HSTS_PRELOAD", default=True)
# https://docs.djangoproject.com/en/dev/ref/middleware/#x-content-type-options-nosniff
SECURE_CONTENT_TYPE_NOSNIFF = env.bool(
    "DJANGO_SECURE_CONTENT_TYPE_NOSNIFF",
    default=True,
)

# CORS
# ------------------------------------------------------------------------------
# 注意：CORS_ALLOW_CREDENTIALS=True 时不能使用 CORS_ALLOW_ALL_ORIGINS=True
# （W3C 规范禁止 Access-Control-Allow-Origin: * 与 Access-Control-Allow-Credentials: true 共存），
# 因此必须用 CORS_ALLOWED_ORIGINS / CORS_ALLOWED_ORIGIN_REGEXES 显式白名单。
CORS_ALLOWED_ORIGINS = [
    "https://holybirdsmarriage.onrender.com",
]

# 可通过环境变量 DJANGO_CORS_ALLOWED_ORIGINS 追加额外域名（逗号分隔）
_extra_cors_origins = env.list("DJANGO_CORS_ALLOWED_ORIGINS", default=[])
if _extra_cors_origins:
    CORS_ALLOWED_ORIGINS = list({*CORS_ALLOWED_ORIGINS, *_extra_cors_origins})

# 允许所有 onrender.com 子域（用于 Render 的预览部署等）
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^https://.*\.onrender\.com$",
]

CORS_ALLOW_CREDENTIALS = True

CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]

# Django 4+ 跨域 POST/PATCH/PUT 时必须把前端域名加入 CSRF 受信任来源
CSRF_TRUSTED_ORIGINS = [
    "https://holybirdsmarriage.onrender.com",
    "https://holy-birds-backend.onrender.com",
]
_extra_csrf_origins = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])
if _extra_csrf_origins:
    CSRF_TRUSTED_ORIGINS = list({*CSRF_TRUSTED_ORIGINS, *_extra_csrf_origins})

# STATIC & MEDIA
# ------------------------
# 添加django-storages支持
INSTALLED_APPS += ["storages"]

# Cloudflare R2 Storage Configuration
# 只有当所有必需的 R2 环境变量都存在时才使用 R2 存储
r2_bucket_name = env("R2_BUCKET_NAME", default=None)
r2_endpoint_url = env("R2_ENDPOINT_URL", default=None)
r2_access_key_id = env("R2_ACCESS_KEY_ID", default=None)
r2_secret_access_key = env("R2_SECRET_ACCESS_KEY", default=None)

if r2_bucket_name and r2_endpoint_url and r2_access_key_id and r2_secret_access_key:
    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
            "OPTIONS": {
                "bucket_name": r2_bucket_name,
                "region_name": "auto",
                "endpoint_url": r2_endpoint_url,
                "access_key": r2_access_key_id,
                "secret_key": r2_secret_access_key,
                "file_overwrite": False,
                "default_acl": "public-read",  # 设置为公共读取
                "querystring_auth": False,  # 不使用预签名URL
                "custom_domain": "pub-e1332821f7ab4f77a298e9bc9e7e63e7.r2.dev",
                "use_ssl": True,
            },
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }
    
    # 媒体文件URL配置
    MEDIA_URL = env("R2_PUBLIC_URL", default="https://pub-e1332821f7ab4f77a298e9bc9e7e63e7.r2.dev/")
    
    # 媒体文件根目录配置（使用R2时不需要本地目录）
    MEDIA_ROOT = None
else:
    # 如果没有配置 R2，使用默认的文件系统存储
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

# Wagtail图片存储配置
# ------------------------------------------------------------------------------
# 配置Wagtail图片使用R2存储
WAGTAILIMAGES_FORMAT_CONVERSIONS = {
    'bmp': 'jpeg',
    'webp': 'jpeg',
}

# 确保Wagtail图片使用R2存储
WAGTAILIMAGES_EXTENSIONS = ['gif', 'jpg', 'jpeg', 'png', 'webp', 'svg']

# 图片处理配置
WAGTAILIMAGES_JPEG_QUALITY = 85
WAGTAILIMAGES_WEBP_QUALITY = 85

# 使用自定义图片模型
WAGTAILIMAGES_IMAGE_MODEL = 'images.CustomImage'

# Wagtail图片处理配置
WAGTAILIMAGES_INDEX_VIEWS = True
WAGTAILIMAGES_DELETE_ORPHANED_IMAGES = True

# 图片缓存配置
WAGTAILIMAGES_CACHE_BACKEND = 'default'

# 图片处理后端配置
WAGTAILIMAGES_BACKEND = 'wagtail.images.backends.pillow.PillowBackend'

# 确保图片URL正确生成
WAGTAILIMAGES_SERVE_METHOD = 'direct'

# 禁用AWS S3文件覆盖警告
AWS_S3_FILE_OVERWRITE = False

# EMAIL
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#email-host
EMAIL_HOST = env("EMAIL_HOST", default="smtp.gmail.com")
# https://docs.djangoproject.com/en/dev/ref/settings/#email-port
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
# https://docs.djangoproject.com/en/dev/ref/settings/#email-use-tls
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
# https://docs.djangoproject.com/en/dev/ref/settings/#email-host-user
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
# https://docs.djangoproject.com/en/dev/ref/settings/#email-host-password
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
# https://docs.djangoproject.com/en/dev/ref/settings/#default-from-email
DEFAULT_FROM_EMAIL = env(
    "DJANGO_DEFAULT_FROM_EMAIL",
    default=EMAIL_HOST_USER or "Holy Marriage Backend <noreply@example.com>",
)
# https://docs.djangoproject.com/en/dev/ref/settings/#server-email
SERVER_EMAIL = env("DJANGO_SERVER_EMAIL", default=DEFAULT_FROM_EMAIL)
# https://docs.djangoproject.com/en/dev/ref/settings/#email-subject-prefix
EMAIL_SUBJECT_PREFIX = env(
    "DJANGO_EMAIL_SUBJECT_PREFIX",
    default="[Holy Marriage Backend] ",
)
ACCOUNT_EMAIL_SUBJECT_PREFIX = EMAIL_SUBJECT_PREFIX

# ADMIN
# ------------------------------------------------------------------------------
# Django Admin URL regex.
ADMIN_URL = env("DJANGO_ADMIN_URL")

# Anymail
# ------------------------------------------------------------------------------
# https://anymail.readthedocs.io/en/stable/installation/#installing-anymail
INSTALLED_APPS += ["anymail"]
# https://docs.djangoproject.com/en/dev/ref/settings/#email-backend
# https://anymail.readthedocs.io/en/stable/installation/#anymail-settings-reference
# https://anymail.readthedocs.io/en/stable/esps
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
ANYMAIL = {}


# LOGGING
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#logging
# See https://docs.djangoproject.com/en/dev/topics/logging for
# more details on how to customize your logging configuration.
# A sample logging configuration. The only tangible logging
# performed by this configuration is to send an email to
# the site admins on every HTTP 500 error when DEBUG=False.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"require_debug_false": {"()": "django.utils.log.RequireDebugFalse"}},
    "formatters": {
        "verbose": {
            "format": "%(levelname)s %(asctime)s %(module)s %(process)d %(thread)d %(message)s",
        },
    },
    "handlers": {
        "mail_admins": {
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "django.utils.log.AdminEmailHandler",
        },
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {"level": "INFO", "handlers": ["console"]},
    "loggers": {
        "django.request": {
            "handlers": ["console", "mail_admins"],
            "level": "WARNING",
            "propagate": True,
        },
        "django.security.DisallowedHost": {
            "level": "ERROR",
            "handlers": ["console", "mail_admins"],
            "propagate": True,
        },
    },
}

# django-rest-framework
# -------------------------------------------------------------------------------
# Tools that generate code samples can use SERVERS to point to the correct domain
SPECTACULAR_SETTINGS["SERVERS"] = [
    {"url": "https://holy-birds-backend.onrender.com", "description": "Production server"},
]
# Your stuff...
# ------------------------------------------------------------------------------
