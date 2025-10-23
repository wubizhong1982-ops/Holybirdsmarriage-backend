from .base import *  # noqa: F403
from .base import INSTALLED_APPS
from .base import MIDDLEWARE
from .base import env

# GENERAL
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#debug
DEBUG = True
# https://docs.djangoproject.com/en/dev/ref/settings/#secret-key
SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="pUFJ2FDbIpX4vzVhll8MqHIlPNeimaoXc5ZaF3uwaNGinYLdY3LVM6lRVjeHFSAn",
)
# https://docs.djangoproject.com/en/dev/ref/settings/#allowed-hosts
ALLOWED_HOSTS = ["localhost", "0.0.0.0", "127.0.0.1"]  # noqa: S104

# DATABASES - 使用环境变量配置远程数据库
# ------------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("POSTGRES_DB", default="holy_marriage_db"),
        "USER": env("POSTGRES_USER", default="root"),
        "PASSWORD": env("POSTGRES_PASSWORD", default="LFMnloJTnMZyFY50penoJB62kD0K3TYh"),
        "HOST": env("POSTGRES_HOST", default="dpg-d3rhu7hr0fns73dlld60-a.oregon-postgres.render.com"),
        "PORT": env("POSTGRES_PORT", default="5432"),
    }
}
DATABASES["default"]["ATOMIC_REQUESTS"] = True

# CACHES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#caches
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "",
    },
}

# EMAIL
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/dev/ref/settings/#email-host
# EMAIL_HOST = env("EMAIL_HOST", default="mailpit")
# https://docs.djangoproject.com/en/dev/ref/settings/#email-port
# EMAIL_PORT = 1025

# WhiteNoise
# ------------------------------------------------------------------------------
# http://whitenoise.evans.io/en/latest/django.html#using-whitenoise-in-development
INSTALLED_APPS = ["whitenoise.runserver_nostatic", *INSTALLED_APPS]


# django-debug-toolbar
# ------------------------------------------------------------------------------
# https://django-debug-toolbar.readthedocs.io/en/latest/installation.html#prerequisites
INSTALLED_APPS += ["debug_toolbar"]
# https://django-debug-toolbar.readthedocs.io/en/latest/installation.html#middleware
MIDDLEWARE += ["debug_toolbar.middleware.DebugToolbarMiddleware"]
# https://django-debug-toolbar.readthedocs.io/en/latest/configuration.html#debug-toolbar-config
DEBUG_TOOLBAR_CONFIG = {
    "DISABLE_PANELS": [
        "debug_toolbar.panels.redirects.RedirectsPanel",
        # Disable profiling panel due to an issue with Python 3.12+:
        # https://github.com/jazzband/django-debug-toolbar/issues/1875
        "debug_toolbar.panels.profiling.ProfilingPanel",
    ],
    "SHOW_TEMPLATE_CONTEXT": True,
}
# https://django-debug-toolbar.readthedocs.io/en/latest/installation.html#internal-ips
INTERNAL_IPS = ["127.0.0.1", "10.0.2.2"]
if env("USE_DOCKER", default="no") == "yes":
    import socket

    hostname, _, ips = socket.gethostbyname_ex(socket.gethostname())
    INTERNAL_IPS += [".".join([*ip.split(".")[:-1], "1"]) for ip in ips]
    
    # ==============================================================================
    # Docker热重载配置区域
    # ==============================================================================
    # RunServerPlus热重载设置
    # ------------------------------------------------------------------------------
    # 这些设置专门为Docker环境中的热重载功能配置
    # 当USE_DOCKER=yes时生效，确保在容器环境中文件变化能被正确检测
    
    # 热重载检测器类型配置
    # 选项: 'auto', 'watchdog', 'stat'
    # 'stat' 模式在Docker环境中最稳定，特别适合Windows Docker环境
    RUNSERVERPLUS_POLLER_RELOADER_TYPE = 'stat'
    
    # 文件变化检测轮询间隔（秒）
    # 较小的值提供更快的重载响应，但会增加CPU使用率
    # 建议值：1-5秒，根据系统性能调整
    RUNSERVERPLUS_POLLER_RELOADER_INTERVAL = 1
    
    # 热重载监控的文件扩展名
    # 指定哪些文件类型的变化会触发服务器重载
    RUNSERVERPLUS_POLLER_RELOADER_EXTRA_FILES = [
        '*.py', '*.html', '*.css', '*.js', '*.json', '*.yaml', '*.yml'
    ]
    
    # 热重载排除目录
    # 这些目录中的文件变化不会触发重载，提高性能
    RUNSERVERPLUS_POLLER_RELOADER_EXCLUDE_DIRS = [
        '.git', '__pycache__', 'node_modules', '.venv', 'venv', 
        'staticfiles', 'media', 'logs'
    ]

# Cloudflare R2 Storage Configuration
# ------------------------------------------------------------------------------
# 添加storages到INSTALLED_APPS
INSTALLED_APPS += ["storages"]

# R2存储配置
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": env("R2_BUCKET_NAME", default="holy-marriage"),
            "region_name": "auto",
            "endpoint_url": env("R2_ENDPOINT_URL", default="https://e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com"),
            "access_key": env("R2_ACCESS_KEY_ID", default="b2f9910ab51390d3176f380fdb67cd46"),
            "secret_key": env("R2_SECRET_ACCESS_KEY", default="57e6daea1e751197d8d764ffc1e5895b06027a9bffb9786e804243b6b05e30d5"),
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
MEDIA_URL = env("R2_PUBLIC_URL", default="https://holy-marriage.e93c946ccfd4cff4d32f4eec14e853f3.r2.cloudflarestorage.com/")

# 媒体文件根目录配置（使用R2时不需要本地目录）
MEDIA_ROOT = None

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

# django-extensions
# ------------------------------------------------------------------------------
# https://django-extensions.readthedocs.io/en/latest/installation_instructions.html#configuration
INSTALLED_APPS += ["django_extensions"]
