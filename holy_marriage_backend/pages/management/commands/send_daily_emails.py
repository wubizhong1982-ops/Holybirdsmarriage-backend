from django.core.management.base import BaseCommand
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from holy_marriage_backend.business.models import Clients
import logging
import re
from datetime import datetime

logger = logging.getLogger(__name__)


def generate_email_content():
    """系统生成邮件内容"""
    today = datetime.now()
    
    # 可以根据日期、节日、客户数据等生成内容
    # 这里是一个简单的示例，您可以根据需要自定义
    content = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background-color: #4a5568;
                color: white;
                padding: 20px;
                text-align: center;
            }}
            .content {{
                padding: 20px;
                background-color: #f7fafc;
            }}
            .footer {{
                text-align: center;
                padding: 20px;
                color: #718096;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>每日问候</h1>
            </div>
            <div class="content">
                <p>亲爱的客户，</p>
                <p>今天是 {today.strftime('%Y年%m月%d日')}，感谢您一直以来的关注和支持！</p>
                <p>我们致力于为您提供最优质的服务。</p>
                <p>祝您今天愉快！</p>
            </div>
            <div class="footer">
                <p>此邮件由系统自动发送，请勿回复。</p>
                <p>&copy; {today.year} Holy Marriage Backend</p>
            </div>
        </div>
    </body>
    </html>
    """
    return content.strip()


class Command(BaseCommand):
    help = '每天自动发送邮件给所有客户'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='只显示将要发送的邮件数量，不实际发送',
        )
        parser.add_argument(
            '--test',
            action='store_true',
            help='测试模式：只发送给前5个客户',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        test_mode = options['test']
        
        # 生成邮件内容
        subject = f"每日问候 - {datetime.now().strftime('%Y年%m月%d日')}"
        content = generate_email_content()
        
        # 获取所有有邮箱的客户
        clients_query = Clients.objects.filter(email__isnull=False).exclude(email='')
        
        if test_mode:
            clients_query = clients_query[:5]
            self.stdout.write(self.style.WARNING('测试模式：只发送给前5个客户'))
        
        clients = clients_query.values_list('email', flat=True).distinct()
        recipient_list = list(clients)
        
        if not recipient_list:
            self.stdout.write(self.style.ERROR('没有找到符合条件的客户邮箱'))
            return
        
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(f'将发送邮件给 {len(recipient_list)} 个客户')
            )
            self.stdout.write(f'收件人列表: {", ".join(recipient_list[:10])}...')
            return
        
        # 发送邮件
        success_count = 0
        failed_count = 0
        failed_emails = []
        
        self.stdout.write(f'开始发送邮件，共 {len(recipient_list)} 个收件人...')
        
        for recipient_email in recipient_list:
            try:
                # 从HTML中提取纯文本
                text_content = re.sub(r'<[^>]+>', '', content).strip()
                if not text_content:
                    text_content = content
                
                # 发送HTML邮件
                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=text_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[recipient_email],
                )
                msg.attach_alternative(content, "text/html")
                msg.send()
                success_count += 1
                
                if success_count % 10 == 0:
                    self.stdout.write(f'已发送 {success_count} 封邮件...')
                    
            except Exception as e:
                error_msg = str(e)
                logger.error(f'邮件发送失败 - 收件人: {recipient_email}, 错误: {error_msg}', exc_info=True)
                failed_count += 1
                failed_emails.append({
                    'email': recipient_email,
                    'error': error_msg
                })
        
        # 输出结果
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS(f'邮件发送完成'))
        self.stdout.write(self.style.SUCCESS(f'成功: {success_count} 封'))
        self.stdout.write(self.style.ERROR(f'失败: {failed_count} 封'))
        self.stdout.write(self.style.SUCCESS(f'总计: {len(recipient_list)} 封'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        
        if failed_emails:
            self.stdout.write('')
            self.stdout.write(self.style.WARNING('失败详情:'))
            for item in failed_emails[:10]:  # 只显示前10个
                self.stdout.write(f"  - {item['email']}: {item['error']}")
        
        logger.info(f'每日邮件发送完成 - 总数: {len(recipient_list)}, 成功: {success_count}, 失败: {failed_count}')

