from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from holy_marriage_backend.business.models import Clients, ClientToken, ClientVerificationToken
from .serializers import (
    ClientRegistrationSerializer,
    ClientLoginSerializer,
    ClientSerializer
)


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
    
    # 创建或获取Token
    # 删除该客户的所有旧token（可选，如果希望支持多设备登录可以保留）
    # ClientToken.objects.filter(client=client).delete()
    
    # 创建新token
    token, created = ClientToken.objects.get_or_create(
        client=client,
        defaults={
            'expires_at': timezone.now() + timedelta(days=30)  # 30天过期
        }
    )
    
    # 如果token已存在但已过期，创建新的
    if not created and token.expires_at and token.expires_at < timezone.now():
        token.delete()
        token = ClientToken.objects.create(
            client=client,
            expires_at=timezone.now() + timedelta(days=30)
        )
    
    client_serializer = ClientSerializer(client)
    
    return Response({
        'success': True,
        'message': '登录成功',
        'token': token.key,
        'client': client_serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def client_profile(request):
    """获取当前登录客户信息"""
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
def client_logout(request):
    """客户退出登录API - 删除当前Token"""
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
        from .serializers import ClientRegistrationSerializer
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

