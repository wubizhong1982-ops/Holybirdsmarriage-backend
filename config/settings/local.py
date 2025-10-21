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
if env("USE_DOCKER") == "yes":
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

# django-extensions
# ------------------------------------------------------------------------------
# https://django-extensions.readthedocs.io/en/latest/installation_instructions.html#configuration
INSTALLED_APPS += ["django_extensions"]
# Celery
# ------------------------------------------------------------------------------

# https://docs.celeryq.dev/en/stable/userguide/configuration.html#task-eager-propagates
CELERY_TASK_EAGER_PROPAGATES = True
# Your stuff...
# ------------------------------------------------------------------------------
