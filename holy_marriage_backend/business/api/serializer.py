from rest_framework import serializers
from django.contrib.auth.hashers import make_password, check_password
from django.db import transaction
from django.utils import timezone
from django.conf import settings
import uuid

from holy_marriage_backend.business.models import Clients, ClientProfiles, ClientToken, ClientVerificationToken
from holy_marriage_backend.images.models import CustomImage
from holy_marriage_backend.utils.email import send_email_async
from wagtail.models import Collection


class ClientRegistrationSerializer(serializers.Serializer):
    """客户注册序列化器"""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    phone = serializers.CharField(required=True, max_length=20)
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=100)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=100)
    country = serializers.CharField(required=True, max_length=100)
    city = serializers.CharField(required=False, allow_blank=True, max_length=100)
    postal_code = serializers.CharField(required=True, max_length=20)
    age = serializers.IntegerField(required=True, min_value=1, max_value=150)
    gender = serializers.CharField(required=True, max_length=20)
    membership_level = serializers.IntegerField(required=False, default=1, min_value=1, max_value=3)  # 1=Brown, 2=Silver, 3=Gold
    avatar = serializers.ImageField(required=False, allow_null=True)
    full_body_photo = serializers.ImageField(required=False, allow_null=True)
    # 照片是否公开（统一控制头像 + 全身照），默认 True
    photos_public = serializers.BooleanField(required=False, default=True)

    def validate_email(self, value):
        """验证邮箱是否已存在"""
        if Clients.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value

    def validate_phone(self, value):
        """验证手机号是否已存在"""
        if Clients.objects.filter(phone=value).exists():
            raise serializers.ValidationError("该手机号已被注册")
        return value

    @transaction.atomic
    def create(self, validated_data):
        """创建客户和客户资料"""
        # 提取图片数据
        avatar_file = validated_data.pop('avatar', None)
        full_body_photo_file = validated_data.pop('full_body_photo', None)
        
        # 生成密码哈希
        password = validated_data.pop('password')
        password_hash = make_password(password)
        
        # 创建客户
        client_id = uuid.uuid4()
        now = timezone.now()
        
        # 处理头像上传
        avatar_id = None
        if avatar_file:
            avatar_id = self._upload_image(avatar_file, 'avatar')
        
        # 处理远景照片上传
        full_body_photo_id = None
        if full_body_photo_file:
            full_body_photo_id = self._upload_image(full_body_photo_file, 'full_body_photo')
        
        # 使用原始SQL插入客户（因为managed=False）
        membership_level = validated_data.get('membership_level', 1)
        photos_public = validated_data.get('photos_public', True)
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO clients 
                (id, email, password_hash, phone, first_name, last_name, is_verified, 
                 avatar_id, full_body_photo_id, photos_public, membership_level, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, [
                client_id,
                validated_data['email'],
                password_hash,
                validated_data['phone'],
                validated_data.get('first_name'),
                validated_data.get('last_name'),
                False,  # is_verified 默认未验证
                avatar_id,
                full_body_photo_id,
                photos_public,  # 照片是否公开，默认 True
                membership_level,  # 1=Brown, 2=Silver, 3=Gold
                'active',  # 新注册默认展示中
                now,
                now
            ])
        
        # 创建客户资料
        client = Clients.objects.get(id=client_id)
        ClientProfiles.objects.create(
            client=client,
            country=validated_data['country'],
            city=validated_data.get('city') or '',
            postal_code=validated_data['postal_code'],
            age=validated_data['age'],
            gender=validated_data['gender'],
            created_at=now
        )
        
        # 发送验证邮件
        self._send_verification_email(client)
        
        return client
    
    def _send_verification_email(self, client):
        """发送验证邮件。

        SMTP 实际投递通过 :func:`send_email_async` 放到后台线程，
        并用 ``transaction.on_commit`` 确保事务提交后再触发，
        避免阻塞注册接口、也避免事务回滚时邮件已发出。
        """
        try:
            from django.template.loader import render_to_string
            from holy_marriage_backend.business.models import ClientVerificationToken
            from django.utils import timezone
            from datetime import timedelta
            
            # 创建验证token
            verification_token = ClientVerificationToken.objects.create(
                client=client,
                expires_at=timezone.now() + timedelta(days=7)  # 7天过期
            )
            
            # 构建验证URL
            # 优先使用HOSTED_URL环境变量
            import os
            import logging
            logger = logging.getLogger(__name__)
            
            hosted_url = os.environ.get('HOSTED_URL')
            logger.info(f'HOSTED_URL from environment: {hosted_url}')
            
            if hosted_url:
                # 如果HOSTED_URL已包含协议，直接使用；否则添加https://
                if hosted_url.startswith('http://') or hosted_url.startswith('https://'):
                    domain = hosted_url.rstrip('/')
                else:
                    domain = f"https://{hosted_url.rstrip('/')}"
                logger.info(f'Using HOSTED_URL: {domain}')
            else:
                # 如果没有HOSTED_URL，尝试使用Site配置
                from django.contrib.sites.models import Site
                try:
                    current_site = Site.objects.get_current()
                    domain = current_site.domain
                    if not domain.startswith('http'):
                        # 判断是生产环境还是开发环境
                        if 'onrender.com' in domain or 'localhost' not in domain:
                            domain = f"https://{domain}"
                        else:
                            domain = f"http://{domain}"
                    logger.info(f'Using Site domain: {domain}')
                except Exception as e:
                    logger.warning(f'Site configuration failed: {e}')
                    # 如果Site未配置，使用默认值
                    if settings.ALLOWED_HOSTS:
                        domain = settings.ALLOWED_HOSTS[0]
                        if 'onrender.com' in domain or 'localhost' not in domain:
                            domain = f"https://{domain}"
                        else:
                            domain = f"http://{domain}"
                        logger.info(f'Using ALLOWED_HOSTS: {domain}')
                    else:
                        domain = "http://localhost:8000"
                        logger.warning(f'Using default domain: {domain}')
            
            verification_url = f"{domain}/api/business/clients/verify/{verification_token.key}/"
            logger.info(f'Generated verification URL: {verification_url}')
            
            # 准备邮件内容
            client_name = client.get_full_name() or client.email or '用户'
            context = {
                'client_name': client_name,
                'verification_url': verification_url,
            }
            
            # 渲染邮件模板
            html_message = render_to_string('client/email/verification_email.html', context)
            plain_message = render_to_string('client/email/verification_email.txt', context)

            recipient = client.email
            subject = '请验证您的邮箱 - Holy Birds Marriage'
            sender = settings.DEFAULT_FROM_EMAIL

            # 注册流程仍在 @transaction.atomic 内：等事务提交后再触发后台线程发送，
            # 这样事务回滚时不会出现"邮件已发但用户没建成"的问题。
            transaction.on_commit(
                lambda: send_email_async(
                    subject=subject,
                    recipient=recipient,
                    body_text=plain_message,
                    body_html=html_message,
                    from_email=sender,
                )
            )

        except Exception as e:
            # 如果邮件发送失败，记录错误但不阻止注册
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'验证邮件发送失败: {str(e)}')
            # 注意：这里不抛出异常，允许注册继续，但客户需要手动请求重新发送验证邮件

    def _upload_image(self, image_file, image_type='avatar'):
        """上传图片到Wagtail并返回图片ID"""
        try:
            # 获取或创建 Client Images collection
            collection, _ = Collection.objects.get_or_create(
                name='Client Images'
            )
            
            # 创建CustomImage实例
            image = CustomImage.objects.create(
                title=f'Client {image_type}',
                file=image_file,
                collection=collection,
                alt_text=f'Client {image_type} image'
            )
            
            return image.id
        except Exception as e:
            # 如果图片上传失败，记录错误但不阻止注册
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'图片上传失败 ({image_type}): {str(e)}')
            return None


class ClientLoginSerializer(serializers.Serializer):
    """客户登录序列化器"""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        """验证邮箱和密码"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        try:
            client = Clients.objects.get(email=email)
        except Clients.DoesNotExist:
            raise serializers.ValidationError({
                'email': '邮箱或密码错误'
            })
        
        # 验证密码
        if not check_password(password, client.password_hash):
            raise serializers.ValidationError({
                'email': '邮箱或密码错误'
            })

        # 注意：邮箱验证检查在视图层处理，便于返回结构化 code 给前端
        # （前端据此展示「重发验证邮件」入口）
        attrs['client'] = client
        return attrs


class ClientSerializer(serializers.ModelSerializer):
    """客户信息序列化器"""
    avatar_url = serializers.SerializerMethodField()
    full_body_photo_url = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Clients
        fields = [
            'id', 'email', 'phone', 'first_name', 'last_name', 'full_name',
            'membership_level', 'is_verified',
            'supreme_expires_at',
            'avatar_url', 'full_body_photo_url', 'photos_public', 'profile',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_full_name(self, obj):
        """获取客户全名"""
        return obj.get_full_name()
    
    def get_avatar_url(self, obj):
        """获取头像URL"""
        if obj.avatar_id and hasattr(obj, 'avatar') and obj.avatar:
            try:
                return obj.avatar.get_rendition('fill-200x200').url
            except:
                return None
        return None
    
    def get_full_body_photo_url(self, obj):
        """获取远景照片URL"""
        if obj.full_body_photo_id and hasattr(obj, 'full_body_photo') and obj.full_body_photo:
            try:
                return obj.full_body_photo.get_rendition('width-800').url
            except:
                return None
        return None
    
    def get_profile(self, obj):
        """获取客户资料"""
        try:
            profile = ClientProfiles.objects.get(client_id=obj.id)
            return {
                'gender': profile.gender,
                'age': profile.age,
                'country': profile.country,
                'city': profile.city,
                'postal_code': profile.postal_code,
                'income': float(profile.income) if profile.income else None,
            }
        except ClientProfiles.DoesNotExist:
            return None


class ClientProfilePatchSerializer(serializers.Serializer):
    """个人资料 PATCH：与注册一致，写入英文国家名、城市、邮编等"""

    first_name = serializers.CharField(required=False, allow_blank=True, max_length=200)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=200)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=50)
    country = serializers.CharField(required=False, allow_blank=True, max_length=200)
    city = serializers.CharField(required=False, allow_blank=True, max_length=200)
    postal_code = serializers.CharField(required=False, allow_blank=True, max_length=50)
    gender = serializers.CharField(required=False, allow_blank=True, max_length=50)
    age = serializers.IntegerField(required=False, allow_null=True, min_value=1, max_value=150)
    # 照片是否公开（统一控制头像 + 全身照）
    photos_public = serializers.BooleanField(required=False)


class ClientListSerializer(serializers.Serializer):
    """客户列表序列化器 - 用于列表展示，只包含必要字段"""
    id = serializers.UUIDField()
    first_name = serializers.CharField(allow_null=True)
    last_name = serializers.CharField(allow_null=True)
    avatar_url = serializers.SerializerMethodField()
    gender = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    income = serializers.SerializerMethodField()
    country = serializers.SerializerMethodField()
    city = serializers.SerializerMethodField()

    def get_avatar_url(self, obj):
        """列表项头像 URL，无头像时返回 null"""
        return obj.get('avatar_url')

    def get_gender(self, obj):
        """获取性别"""
        profile = obj.get('profile')
        return profile.gender if profile else None
    
    def get_age(self, obj):
        """获取年龄"""
        profile = obj.get('profile')
        return profile.age if profile else None
    
    def get_income(self, obj):
        """获取收入"""
        profile = obj.get('profile')
        if profile and profile.income:
            return float(profile.income)
        return None
    
    def get_country(self, obj):
        """获取国家"""
        profile = obj.get('profile')
        return profile.country if profile else None
    
    def get_city(self, obj):
        """获取城市"""
        profile = obj.get('profile')
        return profile.city if profile else None