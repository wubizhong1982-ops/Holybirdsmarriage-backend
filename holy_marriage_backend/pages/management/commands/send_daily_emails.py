from django.core.management.base import BaseCommand
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from holy_marriage_backend.business.models import Clients, ClientProfiles
from django.contrib.sites.models import Site
import logging
import re
from datetime import datetime
import random

logger = logging.getLogger(__name__)


def get_client_avatar_url(client):
    """获取客户头像URL"""
    if client.avatar:
        try:
            # 使用Wagtail的图片服务生成缩略图
            rendition = client.avatar.get_rendition('fill-200x200')
            avatar_url = rendition.url
            
            # 如果URL已经是绝对路径（包含http或https），直接返回
            if avatar_url.startswith('http://') or avatar_url.startswith('https://'):
                return avatar_url
            
            # 否则，使用MEDIA_URL构建完整URL
            # 如果MEDIA_URL是绝对URL，直接拼接
            if hasattr(settings, 'MEDIA_URL') and settings.MEDIA_URL:
                media_url = settings.MEDIA_URL
                if media_url.startswith('http://') or media_url.startswith('https://'):
                    # 确保URL正确拼接
                    if media_url.endswith('/') and avatar_url.startswith('/'):
                        return f"{media_url.rstrip('/')}{avatar_url}"
                    elif not media_url.endswith('/') and not avatar_url.startswith('/'):
                        return f"{media_url}/{avatar_url}"
                    else:
                        return f"{media_url}{avatar_url}"
                else:
                    # MEDIA_URL是相对路径，需要构建完整URL
                    try:
                        current_site = Site.objects.get_current()
                        protocol = 'https' if not settings.DEBUG else 'http'
                        domain = current_site.domain
                        if media_url.startswith('/'):
                            return f"{protocol}://{domain}{media_url}{avatar_url.lstrip('/')}"
                        else:
                            return f"{protocol}://{domain}/{media_url}{avatar_url.lstrip('/')}"
                    except Exception:
                        return avatar_url
            else:
                return avatar_url
        except Exception as e:
            logger.warning(f"无法获取客户 {client.id} 的头像: {e}")
    return None


def get_matched_clients_for_recipient(recipient_client, limit=6):
    """
    为收件人客户获取匹配的客户列表（测试用）
    这里使用随机选择，实际应用中可以根据匹配算法来选择
    """
    # 排除收件人自己
    matched_clients = Clients.objects.filter(
        email__isnull=False
    ).exclude(
        email=''
    ).exclude(
        id=recipient_client.id
    )
    
    # 可以添加匹配逻辑，比如：
    # - 根据年龄范围匹配
    # - 根据地理位置匹配
    # - 根据兴趣爱好匹配
    # 这里为了测试，随机选择
    
    matched_list = list(matched_clients)
    if len(matched_list) > limit:
        matched_list = random.sample(matched_list, limit)
    
    return matched_list


def generate_email_content_with_matched_clients(recipient_name, matched_clients):
    """生成包含匹配客户卡片的HTML邮件内容"""
    today = datetime.now()
    
    # 构建客户卡片HTML
    client_cards_html = ""
    
    if matched_clients:
        for client in matched_clients:
            # 获取客户资料
            try:
                profile = ClientProfiles.objects.get(client=client)
                age = profile.age if profile.age else '未知'
                country = profile.country if profile.country else '未知'
                city = profile.city if profile.city else '未知'
            except ClientProfiles.DoesNotExist:
                age = '未知'
                country = '未知'
                city = '未知'
            
            # 获取客户头像URL
            avatar_url = get_client_avatar_url(client)
            # 获取客户名称：优先使用 first_name + last_name，否则使用 email
            if client.first_name or client.last_name:
                client_name = f"{client.first_name or ''} {client.last_name or ''}".strip()
            else:
                client_name = client.email or '未命名'
            
            # 如果没有头像，使用占位符
            if not avatar_url:
                avatar_url = "https://via.placeholder.com/200x200?text=No+Photo"
            
            # 构建单个客户卡片
            client_cards_html += f"""
            <div class="client-card">
                <div class="client-avatar">
                    <img src="{avatar_url}" alt="{client_name}" onerror="this.src='https://via.placeholder.com/200x200?text=No+Photo'">
                </div>
                <div class="client-info">
                    <h3 class="client-name">{client_name}</h3>
                    <div class="client-details">
                        <div class="detail-item">
                            <span class="icon">🎂</span>
                            <span>年龄: {age}岁</span>
                        </div>
                        <div class="detail-item">
                            <span class="icon">🌍</span>
                            <span>国家: {country}</span>
                        </div>
                        <div class="detail-item">
                            <span class="icon">📍</span>
                            <span>城市: {city}</span>
                        </div>
                    </div>
                </div>
            </div>
            """
    else:
        client_cards_html = """
        <div class="no-matches">
            <p>暂无匹配的客户信息</p>
        </div>
        """
    
    # 构建完整的HTML邮件内容
    content = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>系统匹配客户推荐</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                line-height: 1.6;
                color: #333;
                background-color: #f5f7fa;
            }}
            .email-container {{
                max-width: 800px;
                margin: 0 auto;
                background-color: #ffffff;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            }}
            .email-header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px 30px;
                text-align: center;
            }}
            .email-header h1 {{
                font-size: 28px;
                font-weight: 600;
                margin-bottom: 10px;
            }}
            .email-header p {{
                font-size: 16px;
                opacity: 0.9;
            }}
            .email-content {{
                padding: 40px 30px;
            }}
            .greeting {{
                font-size: 18px;
                color: #333;
                margin-bottom: 30px;
                line-height: 1.8;
            }}
            .section-title {{
                font-size: 22px;
                font-weight: 600;
                color: #667eea;
                margin: 40px 0 20px 0;
                padding-bottom: 10px;
                border-bottom: 2px solid #667eea;
            }}
            .clients-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 25px;
                margin-top: 30px;
            }}
            .client-card {{
                background: white;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                overflow: hidden;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
                border: 1px solid #e0e0e0;
            }}
            .client-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
            }}
            .client-avatar {{
                width: 100%;
                height: 250px;
                overflow: hidden;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .client-avatar img {{
                width: 100%;
                height: 100%;
                object-fit: cover;
            }}
            .client-info {{
                padding: 20px;
            }}
            .client-name {{
                font-size: 20px;
                font-weight: 600;
                color: #333;
                margin-bottom: 15px;
                text-align: center;
            }}
            .client-details {{
                display: flex;
                flex-direction: column;
                gap: 10px;
            }}
            .detail-item {{
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 14px;
                color: #666;
            }}
            .detail-item .icon {{
                color: #667eea;
                width: 24px;
                text-align: center;
                font-size: 16px;
                display: inline-block;
            }}
            .no-matches {{
                text-align: center;
                padding: 40px;
                color: #999;
                font-size: 16px;
            }}
            .email-footer {{
                background-color: #f8f9fa;
                padding: 30px;
                text-align: center;
                color: #666;
                font-size: 14px;
                border-top: 1px solid #e0e0e0;
            }}
            .email-footer p {{
                margin: 5px 0;
            }}
            .cta-button {{
                display: inline-block;
                margin-top: 30px;
                padding: 12px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 6px;
                font-weight: 600;
                transition: opacity 0.3s ease;
            }}
            .cta-button:hover {{
                opacity: 0.9;
            }}
            @media only screen and (max-width: 600px) {{
                .clients-grid {{
                    grid-template-columns: 1fr;
                }}
                .email-header h1 {{
                    font-size: 24px;
                }}
                .email-content {{
                    padding: 20px;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="email-container">
            <div class="email-header">
                <h1>✨ 系统匹配客户推荐</h1>
                <p>为您精心挑选的匹配客户</p>
            </div>
            
            <div class="email-content">
                <div class="greeting">
                    <p>亲爱的 <strong>{recipient_name}</strong>，</p>
                    <p>根据您的资料和偏好，我们为您推荐以下匹配客户。希望您能找到心仪的对象！</p>
                </div>
                
                <div class="section-title">
                    ❤️ 推荐客户
                </div>
                
                <div class="clients-grid">
                    {client_cards_html}
                </div>
                
                <div style="text-align: center; margin-top: 40px;">
                    <a href="#" class="cta-button">查看完整资料</a>
                </div>
            </div>
            
            <div class="email-footer">
                <p><strong>Holy Marriage Backend</strong></p>
                <p>此邮件由系统自动发送，请勿直接回复</p>
                <p>发送时间: {today.strftime('%Y年%m月%d日 %H:%M')}</p>
                <p>&copy; {today.year} Holy Marriage Backend. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return content.strip()


class Command(BaseCommand):
    help = '测试：发送包含匹配客户卡片的邮件到配置的测试邮箱'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='只显示将要发送的邮件信息，不实际发送',
        )
        parser.add_argument(
            '--email',
            type=str,
            help='指定测试邮箱地址（如果不指定，使用EMAIL_HOST_USER或DEFAULT_FROM_EMAIL）',
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=6,
            help='显示的匹配客户数量（默认：6）',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        test_email = options.get('email')
        match_limit = options['limit']
        
        # 获取测试邮箱地址
        if not test_email:
            # 优先使用EMAIL_HOST_USER，否则使用DEFAULT_FROM_EMAIL
            test_email = getattr(settings, 'EMAIL_HOST_USER', None) or getattr(settings, 'DEFAULT_FROM_EMAIL', None)
        
        if not test_email:
            self.stdout.write(
                self.style.ERROR('错误：未找到测试邮箱地址。请使用 --email 参数指定，或配置 EMAIL_HOST_USER 环境变量。')
            )
            return
        
        # 生成邮件主题
        subject = f"系统匹配客户推荐（测试） - {datetime.now().strftime('%Y年%m月%d日')}"
        
        # 从数据库中随机选择一个客户作为"收件人"（仅用于展示，实际发送到测试邮箱）
        sample_client = Clients.objects.filter(email__isnull=False).exclude(email='').first()
        recipient_name = "测试用户"
        if sample_client:
            # 获取客户名称：优先使用 first_name + last_name，否则使用 email
        if sample_client and (sample_client.first_name or sample_client.last_name):
            recipient_name = f"{sample_client.first_name or ''} {sample_client.last_name or ''}".strip()
        elif sample_client:
            recipient_name = sample_client.email or '测试用户'
        else:
            recipient_name = '测试用户'
        
        # 获取匹配的客户（随机选择）
        all_clients = Clients.objects.filter(email__isnull=False).exclude(email='')
        matched_clients = list(all_clients)
        
        if len(matched_clients) > match_limit:
            matched_clients = random.sample(matched_clients, match_limit)
        
        if not matched_clients:
            self.stdout.write(self.style.ERROR('没有找到可用的客户数据'))
            return
        
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(f'将发送测试邮件到: {test_email}')
            )
            self.stdout.write(f'将包含 {len(matched_clients)} 个匹配客户')
            self.stdout.write('匹配客户列表:')
            for i, client in enumerate(matched_clients[:5], 1):
                # 获取客户名称：优先使用 first_name + last_name，否则使用 email
            if client.first_name or client.last_name:
                client_name = f"{client.first_name or ''} {client.last_name or ''}".strip()
            else:
                client_name = client.email or '未命名'
                self.stdout.write(f'  {i}. {client_name}')
            return
        
        # 生成邮件内容
        try:
            content = generate_email_content_with_matched_clients(recipient_name, matched_clients)
            
            # 从HTML中提取纯文本
            text_content = re.sub(r'<[^>]+>', '', content).strip()
            if not text_content:
                text_content = f"系统为您推荐了 {len(matched_clients)} 个匹配客户，请查看HTML版本邮件。"
            
            # 发送HTML邮件
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[test_email],
            )
            msg.attach_alternative(content, "text/html")
            msg.send()
            
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS('=' * 60))
            self.stdout.write(self.style.SUCCESS('✓ 测试邮件发送成功！'))
            self.stdout.write(self.style.SUCCESS(f'收件人: {test_email}'))
            self.stdout.write(self.style.SUCCESS(f'包含 {len(matched_clients)} 个匹配客户'))
            self.stdout.write(self.style.SUCCESS('=' * 60))
            
            logger.info(
                f'测试邮件发送成功 - 收件人: {test_email}, 匹配客户数: {len(matched_clients)}'
            )
            
        except Exception as e:
            error_msg = str(e)
            logger.error(
                f'测试邮件发送失败 - 收件人: {test_email}, 错误: {error_msg}',
                exc_info=True
            )
            self.stdout.write('')
            self.stdout.write(self.style.ERROR('=' * 60))
            self.stdout.write(self.style.ERROR('✗ 测试邮件发送失败！'))
            self.stdout.write(self.style.ERROR(f'收件人: {test_email}'))
            self.stdout.write(self.style.ERROR(f'错误: {error_msg}'))
            self.stdout.write(self.style.ERROR('=' * 60))
            raise

