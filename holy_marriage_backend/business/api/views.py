from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from holy_marriage_backend.business.models import Clients, ClientToken, ClientVerificationToken, ClientProfiles
from .serializer import (
    ClientRegistrationSerializer,
    ClientLoginSerializer,
    ClientSerializer,
    ClientListSerializer
)
from django.core.paginator import Paginator
from django.db.models import Q


def get_client_token_from_request(request):
    """从请求中提取客户Token"""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header.startswith('Token '):
        return None
    return auth_header.replace('Token ', '')


@api_view(['POST'])
@permission_classes([AllowAny])
def client_register(request):
    """客户注册API"""
    serializer = ClientRegistrationSerializer(data=request.data)
    
    if serializer.is_valid():
        client = serializer.save()
        
        # 返回客户信息（不包含密码）
        client_serializer = ClientSerializer(client)
        return Response({
            'success': True,
            'message': '注册成功，请等待管理员验证',
            'client': client_serializer.data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def client_login(request):
    """客户登录API"""
    serializer = ClientLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    client = serializer.validated_data['client']
    
    # 创建新token（每次登录都创建新token，支持多设备登录）
    # 如果需要单设备登录，可以取消下面的注释来删除旧token
    # ClientToken.objects.filter(client=client).delete()
    
    # 创建新token（key会在save时自动生成）
    token = ClientToken.objects.create(
        client=client,
        created_at=timezone.now(),
        expires_at=timezone.now() + timedelta(days=30)  # 30天过期
    )
    
    client_serializer = ClientSerializer(client)
    
    return Response({
        'success': True,
        'message': '登录成功',
        'token': token.key,
        'client': client_serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_profile(request):
    """获取当前登录客户信息（使用客户 Token，视图内自校验）"""
    # 从请求头获取token
    token_key = get_client_token_from_request(request)
    if not token_key:
        return Response({
            'success': False,
            'error': '未提供有效的认证Token'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    try:
        token = ClientToken.objects.get(key=token_key)
        
        # 检查token是否过期
        if token.expires_at and token.expires_at < timezone.now():
            return Response({
                'success': False,
                'error': 'Token已过期，请重新登录'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        client = token.client
        client_serializer = ClientSerializer(client)
        
        return Response({
            'success': True,
            'client': client_serializer.data
        }, status=status.HTTP_200_OK)
        
    except ClientToken.DoesNotExist:
        return Response({
            'success': False,
            'error': '无效的Token'
        }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_logout(request):
    """客户退出登录API - 删除当前Token（使用客户 Token，视图内自校验）"""
    # 从请求头获取token
    token_key = get_client_token_from_request(request)
    if not token_key:
        return Response({
            'success': False,
            'error': '未提供有效的认证Token'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    try:
        token = ClientToken.objects.get(key=token_key)
        # 删除Token
        token.delete()
        
        return Response({
            'success': True,
            'message': '退出登录成功'
        }, status=status.HTTP_200_OK)
        
    except ClientToken.DoesNotExist:
        # Token不存在也返回成功（幂等性）
        return Response({
            'success': True,
            'message': '退出登录成功'
        }, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def client_verify(request, token_key):
    """客户邮箱验证API"""
    try:
        verification_token = ClientVerificationToken.objects.get(key=token_key)
        
        # 检查token是否过期
        if verification_token.expires_at < timezone.now():
            return Response({
                'success': False,
                'error': '验证链接已过期，请重新注册或请求新的验证邮件'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证客户
        client = verification_token.client
        
        # 如果已经验证过，直接返回成功
        if client.is_verified:
            return Response({
                'success': True,
                'message': '您的邮箱已验证'
            }, status=status.HTTP_200_OK)
        
        # 更新客户验证状态
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE clients 
                SET is_verified = %s, updated_at = %s
                WHERE id = %s
            """, [True, timezone.now(), client.id])
        
        # 验证成功后删除验证Token（验证状态已保存在clients.is_verified中）
        verification_token.delete()
        
        return Response({
            'success': True,
            'message': '邮箱验证成功！您现在可以登录了'
        }, status=status.HTTP_200_OK)
        
    except ClientVerificationToken.DoesNotExist:
        return Response({
            'success': False,
            'error': '无效的验证链接'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def client_resend_verification(request):
    """重新发送验证邮件API"""
    email = request.data.get('email')
    
    if not email:
        return Response({
            'success': False,
            'error': '请提供邮箱地址'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        client = Clients.objects.get(email=email)
        
        # 如果已经验证，不需要重新发送
        if client.is_verified:
            return Response({
                'success': True,
                'message': '您的邮箱已验证，无需重新验证'
            }, status=status.HTTP_200_OK)
        
        # 发送验证邮件（复用序列化器中的方法）
        from .serializer import ClientRegistrationSerializer
        serializer = ClientRegistrationSerializer()
        serializer._send_verification_email(client)
        
        return Response({
            'success': True,
            'message': '验证邮件已重新发送，请查收'
        }, status=status.HTTP_200_OK)
        
    except Clients.DoesNotExist:
        return Response({
            'success': False,
            'error': '该邮箱未注册'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_list(request):
    """获取客户列表API - 支持筛选和分页。支持员工 Token 或客户 Token 认证（视图内自校验）。"""
    # 1) 尝试客户 Token 认证
    token_key = get_client_token_from_request(request)
    client_token_valid = False
    if token_key:
        try:
            token = ClientToken.objects.get(key=token_key)
            if token.expires_at and token.expires_at < timezone.now():
                return Response({
                    'success': False,
                    'error': 'Token已过期，请重新登录'
                }, status=status.HTTP_401_UNAUTHORIZED)
            client_token_valid = True
        except ClientToken.DoesNotExist:
            pass
    # 2) 未通过客户 Token 时，允许员工 Token（DRF TokenAuthentication 会设置 request.user）
    if not client_token_valid and not request.user.is_authenticated:
        return Response({
            'success': False,
            'error': '未提供有效的认证Token'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    try:
        # 获取筛选参数
        country = request.GET.get('country', '').strip()
        city = request.GET.get('city', '').strip()
        gender = request.GET.get('gender', '').strip()
        age_min = request.GET.get('age_min')
        age_max = request.GET.get('age_max')
        income_min = request.GET.get('income_min')
        income_max = request.GET.get('income_max')
        
        # 分页参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 9))
        
        # 构建查询
        # 首先通过ClientProfiles进行筛选
        profiles_query = ClientProfiles.objects.all()
        
        # 国家筛选（精确匹配）
        if country:
            profiles_query = profiles_query.filter(country=country)
        
        # 城市筛选（模糊匹配）
        if city:
            profiles_query = profiles_query.filter(city__icontains=city)
        
        # 称谓/性别筛选（精确匹配）
        if gender:
            profiles_query = profiles_query.filter(gender=gender)
        
        # 年龄范围筛选
        if age_min:
            try:
                age_min = int(age_min)
                profiles_query = profiles_query.filter(age__gte=age_min)
            except ValueError:
                pass
        
        if age_max:
            try:
                age_max = int(age_max)
                profiles_query = profiles_query.filter(age__lte=age_max)
            except ValueError:
                pass
        
        # 收入范围筛选
        if income_min:
            try:
                income_min = float(income_min)
                profiles_query = profiles_query.filter(income__gte=income_min)
            except ValueError:
                pass
        
        if income_max:
            try:
                income_max = float(income_max)
                profiles_query = profiles_query.filter(income__lte=income_max)
            except ValueError:
                pass
        
        # 获取符合条件的客户ID列表
        client_ids = profiles_query.values_list('client', flat=True)
        
        # 获取客户对象（预取 avatar 用于列表头像）
        clients = Clients.objects.filter(id__in=client_ids).select_related('avatar')
        
        # 分页
        paginator = Paginator(clients, page_size)
        try:
            clients_page = paginator.page(page)
        except:
            clients_page = paginator.page(1)
        
        # 准备返回数据
        # 需要同时获取profile信息
        profiles_dict = {}
        if client_ids:
            profiles = ClientProfiles.objects.filter(client__in=clients_page.object_list)
            profiles_dict = {profile.client_id: profile for profile in profiles}
        
        # 序列化数据
        results = []
        for client in clients_page.object_list:
            profile = profiles_dict.get(client.id)
            avatar_url = None
            if getattr(client, 'avatar', None) and client.avatar_id:
                try:
                    avatar_url = client.avatar.get_rendition('fill-200x200').url
                except Exception:
                    pass
            client_data = {
                'id': client.id,
                'first_name': client.first_name,
                'last_name': client.last_name,
                'profile': profile,
                'avatar_url': avatar_url,
            }
            serializer = ClientListSerializer(client_data)
            results.append(serializer.data)
        
        return Response({
            'success': True,
            'data': results,
            'pagination': {
                'page': clients_page.number,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'total_count': paginator.count,
                'has_next': clients_page.has_next(),
                'has_previous': clients_page.has_previous(),
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        import traceback
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f'获取客户列表失败: {str(e)}')
        logger.error(traceback.format_exc())
        return Response({
            'success': False,
            'error': '获取客户列表失败'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 项目允许选择的国家（仅加拿大、中国）
ALLOWED_COUNTRIES = [
    {'code': 'ca', 'name': 'Canada'},
    {'code': 'cn', 'name': 'China'},
]


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def countries_list(request):
    """返回项目允许的国家列表（供注册、筛选等下拉使用）"""
    return Response({
        'success': True,
        'data': ALLOWED_COUNTRIES,
    }, status=status.HTTP_200_OK)


# 前端/常用国家名 -> Zippopotam 使用的 ISO 3166-1 两字母代码
POSTAL_LOOKUP_COUNTRY_TO_ISO = {
    'canada': 'ca',
    'usa': 'us',
    'us': 'us',
    'china': 'cn',
    'cn': 'cn',
    'ca': 'ca',
    'gb': 'gb',
    'uk': 'gb',
    'australia': 'au',
    'au': 'au',
    'germany': 'de',
    'de': 'de',
    'france': 'fr',
    'fr': 'fr',
}


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def postal_lookup(request):
    """
    根据国家与邮编查询对应的国家名与城市名（英文）。
    后端调用 Zippopotam 免费接口，返回统一英文地名，供注册等场景使用。
    """
    import json
    import urllib.request
    import urllib.error
    import urllib.parse

    country = (request.GET.get('country') or '').strip()
    postal_code = (request.GET.get('postal_code') or '').strip().replace(' ', '')

    if not country or not postal_code:
        return Response({
            'success': False,
            'error': '缺少参数 country 或 postal_code'
        }, status=status.HTTP_400_BAD_REQUEST)

    country_lower = country.lower()
    country_iso = POSTAL_LOOKUP_COUNTRY_TO_ISO.get(country_lower) or (country_lower if len(country_lower) == 2 else None)
    if not country_iso:
        return Response({
            'success': False,
            'error': f'不支持的国家: {country}，请使用 ISO 两字母代码（如 ca, us, cn）或英文名（如 canada, usa, china）'
        }, status=status.HTTP_400_BAD_REQUEST)

    # 加拿大邮编在 Zippopotam 只支持前 3 位（FSA），完整 6 位会 404，故仅传前 3 位
    postal_for_api = postal_code[:3] if country_iso == 'ca' and len(postal_code) >= 3 else postal_code
    url = f'https://api.zippopotam.us/{country_iso}/{urllib.parse.quote(postal_for_api)}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'HolyMarriageBackend/1.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return Response({
                'success': False,
                'error': '未找到该邮编对应的地址'
            }, status=status.HTTP_404_NOT_FOUND)
        return Response({
            'success': False,
            'error': f'邮编服务暂时不可用: HTTP {e.code}'
        }, status=status.HTTP_502_BAD_GATEWAY)
    except (urllib.error.URLError, OSError) as e:
        return Response({
            'success': False,
            'error': '无法连接邮编查询服务，请稍后重试'
        }, status=status.HTTP_502_BAD_GATEWAY)
    except Exception as e:
        return Response({
            'success': False,
            'error': '邮编查询失败'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Zippopotam 返回: country, country abbreviation, post code, places[]
    country_name = data.get('country') or ''
    places = data.get('places') or []
    place = places[0] if places else {}
    city = place.get('place name') or ''
    state = place.get('state') or ''
    return Response({
        'success': True,
        'country': country_name,
        'city': city,
        'state': state,
        'postal_code': postal_code,  # 返回用户传入的完整邮编
    }, status=status.HTTP_200_OK)