# Celery 任务已停用，改用 Render Cron Jobs 实现定时任务
# 如需重新启用 Celery，请取消下面的注释

# from celery import shared_task
# from .models import User
#
#
# @shared_task()
# def get_users_count():
#     """A pointless Celery task to demonstrate usage."""
#     return User.objects.count()
