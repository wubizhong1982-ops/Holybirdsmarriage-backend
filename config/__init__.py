# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
# Celery 已停用，改用 Render Cron Jobs
# from .celery_app import app as celery_app

# __all__ = ("celery_app",)  # Celery 已停用
