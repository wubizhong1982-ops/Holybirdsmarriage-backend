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
        """
        重写 send_mail 方法，确保密码重置邮件能正常发送。
        即使 ACCOUNT_EMAIL_VERIFICATION = "none"，密码重置邮件也应该能够发送。
        
        使用项目中已有的邮件发送方式（send_mail），确保与项目其他邮件发送保持一致。
        """
        from django.template.loader import render_to_string
        from django.utils.html import strip_tags
        import logging
        import json
        import os
        from datetime import datetime
        
        logger = logging.getLogger(__name__)
        
        # #region agent log
        try:
            log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
            log_entry = {
                "id": f"log_{int(datetime.now().timestamp() * 1000)}_entry",
                "timestamp": int(datetime.now().timestamp() * 1000),
                "location": "adapters.py:37",
                "message": "send_mail function entry",
                "data": {
                    "template_prefix": template_prefix,
                    "email": email,
                    "has_context": bool(context)
                },
                "sessionId": "debug-session",
                "runId": "run1",
                "hypothesisId": "A,B,C"
            }
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        except Exception:
            pass
        # #endregion
        
        # 对于密码重置邮件，确保能够发送
        # django-allauth 使用 template_prefix 来标识邮件类型
        # 密码重置邮件的 template_prefix 通常是 'account/email/password_reset_key'
        
        # #region agent log
        try:
            log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
            email_host = getattr(settings, 'EMAIL_HOST', 'NOT_SET')
            email_port = getattr(settings, 'EMAIL_PORT', 'NOT_SET')
            email_user = getattr(settings, 'EMAIL_HOST_USER', 'NOT_SET')
            email_password_set = bool(getattr(settings, 'EMAIL_HOST_PASSWORD', ''))
            email_backend = getattr(settings, 'EMAIL_BACKEND', 'NOT_SET')
            email_timeout = getattr(settings, 'EMAIL_TIMEOUT', 'NOT_SET')
            default_from = getattr(settings, 'DEFAULT_FROM_EMAIL', 'NOT_SET')
            log_entry = {
                "id": f"log_{int(datetime.now().timestamp() * 1000)}_config",
                "timestamp": int(datetime.now().timestamp() * 1000),
                "location": "adapters.py:80",
                "message": "Email configuration before send",
                "data": {
                    "EMAIL_HOST": email_host,
                    "EMAIL_PORT": email_port,
                    "EMAIL_HOST_USER": email_user if email_user != 'NOT_SET' else 'NOT_SET',
                    "EMAIL_HOST_USER_EMPTY": email_user == '',
                    "EMAIL_HOST_PASSWORD_SET": email_password_set,
                    "EMAIL_BACKEND": email_backend,
                    "EMAIL_TIMEOUT": email_timeout,
                    "DEFAULT_FROM_EMAIL": default_from
                },
                "sessionId": "debug-session",
                "runId": "run1",
                "hypothesisId": "A,C,E"
            }
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        except Exception:
            pass
        # #endregion
        
        # 检查邮件配置是否完整
        email_host = getattr(settings, 'EMAIL_HOST', '')
        email_user = getattr(settings, 'EMAIL_HOST_USER', '')
        email_password = getattr(settings, 'EMAIL_HOST_PASSWORD', '')
        
        # #region agent log
        try:
            log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
            log_entry = {
                "id": f"log_{int(datetime.now().timestamp() * 1000)}_config_check",
                "timestamp": int(datetime.now().timestamp() * 1000),
                "location": "adapters.py:115",
                "message": "Email config validation",
                "data": {
                    "EMAIL_HOST_SET": bool(email_host),
                    "EMAIL_HOST_USER_SET": bool(email_user),
                    "EMAIL_HOST_USER_EMPTY": email_user == '',
                    "EMAIL_HOST_PASSWORD_SET": bool(email_password),
                    "config_complete": bool(email_host and email_user and email_password)
                },
                "sessionId": "debug-session",
                "runId": "run1",
                "hypothesisId": "C"
            }
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        except Exception:
            pass
        # #endregion
        
        if not email_host or not email_user or not email_password:
            error_msg = f'邮件配置不完整: EMAIL_HOST={bool(email_host)}, EMAIL_HOST_USER={bool(email_user)}, EMAIL_HOST_PASSWORD={bool(email_password)}。请在生产环境设置 EMAIL_HOST_USER 环境变量。'
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        try:
            # 尝试渲染邮件主题
            try:
                subject = render_to_string(f'{template_prefix}_subject.txt', context).strip()
            except Exception:
                # 如果没有主题模板，使用默认主题
                subject = _('Password Reset')
            
            # 尝试渲染邮件内容（HTML）
            html_message = None
            try:
                html_message = render_to_string(f'{template_prefix}.html', context)
            except Exception:
                pass
            
            # 尝试渲染纯文本内容
            try:
                message = render_to_string(f'{template_prefix}.txt', context)
            except Exception:
                # 如果没有文本模板，从HTML中提取
                if html_message:
                    message = strip_tags(html_message)
                else:
                    message = _('Please use the link below to reset your password.')
            
            # #region agent log
            try:
                log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                log_entry = {
                    "id": f"log_{int(datetime.now().timestamp() * 1000)}_before_send",
                    "timestamp": int(datetime.now().timestamp() * 1000),
                    "location": "adapters.py:80",
                    "message": "Before send_mail call",
                    "data": {
                        "subject": subject[:50] if subject else None,
                        "message_length": len(message) if message else 0,
                        "has_html": bool(html_message),
                        "from_email": settings.DEFAULT_FROM_EMAIL,
                        "recipient": email
                    },
                    "sessionId": "debug-session",
                    "runId": "run1",
                    "hypothesisId": "B,D"
                }
                with open(log_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except Exception:
                pass
            # #endregion
            
            # 使用项目中已有的邮件发送方式（参考 SendEmailAPIView 的实现）
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
            
            # #region agent log
            try:
                log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                log_entry = {
                    "id": f"log_{int(datetime.now().timestamp() * 1000)}_success",
                    "timestamp": int(datetime.now().timestamp() * 1000),
                    "location": "adapters.py:89",
                    "message": "send_mail succeeded",
                    "data": {"email": email},
                    "sessionId": "debug-session",
                    "runId": "run1",
                    "hypothesisId": "ALL"
                }
                with open(log_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except Exception:
                pass
            # #endregion
            
            logger.info(f'密码重置邮件发送成功: {email}')
            
        except Exception as e:
            # #region agent log
            try:
                log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                error_type = type(e).__name__
                error_msg = str(e)
                error_args = getattr(e, 'args', [])
                log_entry = {
                    "id": f"log_{int(datetime.now().timestamp() * 1000)}_error",
                    "timestamp": int(datetime.now().timestamp() * 1000),
                    "location": "adapters.py:91",
                    "message": "send_mail exception caught",
                    "data": {
                        "error_type": error_type,
                        "error_message": error_msg,
                        "error_args": [str(arg) for arg in error_args[:3]],
                        "template_prefix": template_prefix,
                        "email": email
                    },
                    "sessionId": "debug-session",
                    "runId": "run1",
                    "hypothesisId": "B,D"
                }
                with open(log_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except Exception:
                pass
            # #endregion
            
            # 如果自定义发送失败，回退到父类方法
            logger.warning(f'自定义邮件发送失败，使用父类方法: {e}', exc_info=True)
            # 对于密码重置邮件，确保能够发送
            if 'password_reset' in template_prefix:
                # #region agent log
                try:
                    log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                    log_entry = {
                        "id": f"log_{int(datetime.now().timestamp() * 1000)}_fallback",
                        "timestamp": int(datetime.now().timestamp() * 1000),
                        "location": "adapters.py:95",
                        "message": "Attempting parent send_mail fallback",
                        "data": {"template_prefix": template_prefix},
                        "sessionId": "debug-session",
                        "runId": "run1",
                        "hypothesisId": "E"
                    }
                    with open(log_path, 'a', encoding='utf-8') as f:
                        f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                except Exception:
                    pass
                # #endregion
                try:
                    # 调用父类方法作为备选
                    super().send_mail(template_prefix, email, context)
                    # #region agent log
                    try:
                        log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                        log_entry = {
                            "id": f"log_{int(datetime.now().timestamp() * 1000)}_parent_success",
                            "timestamp": int(datetime.now().timestamp() * 1000),
                            "location": "adapters.py:98",
                            "message": "Parent send_mail succeeded",
                            "data": {},
                            "sessionId": "debug-session",
                            "runId": "run1",
                            "hypothesisId": "E"
                        }
                        with open(log_path, 'a', encoding='utf-8') as f:
                            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                    except Exception:
                        pass
                    # #endregion
                except Exception as parent_error:
                    # #region agent log
                    try:
                        log_path = r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log'
                        log_entry = {
                            "id": f"log_{int(datetime.now().timestamp() * 1000)}_parent_error",
                            "timestamp": int(datetime.now().timestamp() * 1000),
                            "location": "adapters.py:100",
                            "message": "Parent send_mail also failed",
                            "data": {
                                "error_type": type(parent_error).__name__,
                                "error_message": str(parent_error)
                            },
                            "sessionId": "debug-session",
                            "runId": "run1",
                            "hypothesisId": "E"
                        }
                        with open(log_path, 'a', encoding='utf-8') as f:
                            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                    except Exception:
                        pass
                    # #endregion
                    logger.error(f'父类邮件发送也失败: {parent_error}', exc_info=True)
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
