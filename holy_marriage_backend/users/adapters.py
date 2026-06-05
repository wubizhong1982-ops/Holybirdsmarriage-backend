from __future__ import annotations

import typing

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.mail import send_mail

if typing.TYPE_CHECKING:
    from allauth.socialaccount.models import SocialLogin
    from django.http import HttpRequest

    from holy_marriage_backend.users.models import User


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        return getattr(settings, "ACCOUNT_ALLOW_REGISTRATION", True)
    
    def save_user(self, request, user, form, commit=True):
        """
        Saves a new `User` instance using information provided in the
        signup form.
        """
        from .models import User
        
        user = super().save_user(request, user, form, commit=False)
        # Set is_admin_approved to False for new users
        user.is_admin_approved = False
        if commit:
            user.save()
        return user
    
    def send_mail(self, template_prefix, email, context):
        """重写 send_mail，确保密码重置等 allauth 邮件能正常发送。

        即使 ``ACCOUNT_EMAIL_VERIFICATION = "none"``，密码重置邮件也应该走得通。
        发送方式与项目其他邮件统一（使用 Django 自带 send_mail，复用 SMTP 配置）。
        """
        from django.template.loader import render_to_string
        from django.utils.html import strip_tags
        import logging

        logger = logging.getLogger(__name__)

        # 检查邮件配置是否完整
        email_host = getattr(settings, 'EMAIL_HOST', '')
        email_user = getattr(settings, 'EMAIL_HOST_USER', '')
        email_password = getattr(settings, 'EMAIL_HOST_PASSWORD', '')

        if not email_host or not email_user or not email_password:
            error_msg = (
                '邮件配置不完整: '
                f'EMAIL_HOST={bool(email_host)}, '
                f'EMAIL_HOST_USER={bool(email_user)}, '
                f'EMAIL_HOST_PASSWORD={bool(email_password)}。'
                '请在生产环境设置相应环境变量。'
            )
            logger.error(error_msg)
            raise ValueError(error_msg)

        try:
            try:
                subject = render_to_string(f'{template_prefix}_subject.txt', context).strip()
            except Exception:
                subject = _('Password Reset')

            html_message = None
            try:
                html_message = render_to_string(f'{template_prefix}.html', context)
            except Exception:
                pass

            try:
                message = render_to_string(f'{template_prefix}.txt', context)
            except Exception:
                if html_message:
                    message = strip_tags(html_message)
                else:
                    message = _('Please use the link below to reset your password.')

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
            logger.info('密码重置/账号邮件发送成功: %s', email)

        except Exception as e:
            logger.warning('自定义邮件发送失败，尝试 allauth 默认实现兜底: %s', e, exc_info=True)
            # 对密码重置邮件特别保底——这是登录恢复的关键路径
            if 'password_reset' in template_prefix:
                try:
                    super().send_mail(template_prefix, email, context)
                except Exception as parent_error:
                    logger.error('父类邮件发送也失败: %s', parent_error, exc_info=True)
                    raise
    


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(
        self,
        request: HttpRequest,
        sociallogin: SocialLogin,
    ) -> bool:
        return getattr(settings, "ACCOUNT_ALLOW_REGISTRATION", True)

    def populate_user(
        self,
        request: HttpRequest,
        sociallogin: SocialLogin,
        data: dict[str, typing.Any],
    ) -> User:
        """
        Populates user information from social provider info.

        See: https://docs.allauth.org/en/latest/socialaccount/advanced.html#creating-and-populating-user-instances
        """
        user = super().populate_user(request, sociallogin, data)
        if not user.name:
            if name := data.get("name"):
                user.name = name
            elif first_name := data.get("first_name"):
                user.name = first_name
                if last_name := data.get("last_name"):
                    user.name += f" {last_name}"
        return user
