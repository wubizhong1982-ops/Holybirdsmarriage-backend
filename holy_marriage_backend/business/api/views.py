from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from holy_marriage_backend.business.models import (
    Clients,
    ClientToken,
    ClientVerificationToken,
    ClientProfiles,
    Questionnaires,
    QuestionnaireSections,
    Questions,
    ClientAnswers,
    ClientQuestionnaireStatus,
    ExpectationQuestionReference,
    ExpectationQuestionConfig,
    ClientExpectationCriteriaWeight,
)
from .serializer import (
    ClientRegistrationSerializer,
    ClientLoginSerializer,
    ClientSerializer,
    ClientListSerializer
)
from django.core.paginator import Paginator
from django.db import connection
from django.db.models import Q
from django.db.utils import ProgrammingError
import logging

logger = logging.getLogger(__name__)


def api_error_response(
    error,
    error_code,
    status_code=400,
    detail=None,
    field_errors=None,
    request=None,
    view_name=None,
):
    """
    统一客户端 API 错误响应，便于前端根据 error_code 做分支与展示。
    - error: 给用户看的简短说明
    - error_code: 前端可据此做 i18n 或分支（如 TOKEN_EXPIRED 跳登录）
    - detail: 可选，更详细的说明或调试提示
    - field_errors: 可选，字段级错误，如 {"criteria": ["至少一项"]}
    """
    if request and view_name:
        logger.warning(
            "API error [%s] %s: %s (detail=%s)",
            error_code,
            view_name,
            error,
            detail,
            extra={"path": getattr(request, "path", None), "method": getattr(request, "method", None)},
        )
    body = {
        "success": False,
        "error": error,
        "error_code": error_code,
    }
    if detail is not None:
        body["detail"] = detail
    if field_errors is not None:
        body["field_errors"] = field_errors
    return Response(body, status=status_code)


# 前端可统一解析：success=false 时必有 error + error_code；可选 detail（调试/详情）、field_errors（字段错误）


def get_client_token_from_request(request):
    """从请求中提取客户Token"""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header.startswith('Token '):
        return None
    return auth_header.replace('Token ', '')


def get_client_from_request(request):
    """
    从请求中解析客户 Token，返回 (client, error_response)。
    若 error_response 不为 None，调用方应直接 return error_response。
    用于客户端问卷等需要客户登录的 API，便于统一 401 错误信息供前端调试。
    """
    token_key = get_client_token_from_request(request)
    if not token_key:
        return None, Response({
            'success': False,
            'error': '未提供认证信息',
            'error_code': 'MISSING_TOKEN',
            'detail': '请在请求头中携带 Authorization: Token <token_key>',
        }, status=status.HTTP_401_UNAUTHORIZED)
    try:
        token = ClientToken.objects.get(key=token_key)
    except ClientToken.DoesNotExist:
        return None, Response({
            'success': False,
            'error': '无效的登录凭证',
            'error_code': 'INVALID_TOKEN',
            'detail': 'Token 不存在或已失效，请重新登录',
        }, status=status.HTTP_401_UNAUTHORIZED)
    if token.expires_at and token.expires_at < timezone.now():
        return None, Response({
            'success': False,
            'error': '登录已过期',
            'error_code': 'TOKEN_EXPIRED',
            'detail': 'Token 已过期，请重新登录',
        }, status=status.HTTP_401_UNAUTHORIZED)
    return token.client, None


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
        
        # 仅展示 status=active 的客户；置顶优先（pinned_until 降序），再按创建时间
        clients = (
            Clients.objects.filter(id__in=client_ids, status='active')
            .select_related('avatar')
            .order_by('-pinned_until', '-created_at')
        )
        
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


# ---------- 客户端问卷与答案 API（需客户 Token） ----------

@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_questionnaire_sections(request):
    """
    获取注册问卷及其章节列表，供「我的主页」等使用。
    可选返回当前客户在各章节的完成进度（status, progress_pct）。
    """
    client, err = get_client_from_request(request)
    if err is not None:
        return err

    questionnaire_id = (request.GET.get('questionnaire_id') or '').strip() or None
    include_progress = request.GET.get('include_progress', 'true').lower() in ('1', 'true', 'yes')

    try:
        qs = Questionnaires.objects.filter(is_active=True).exclude(name='expectation_questionnaire')
        if questionnaire_id:
            qs = qs.filter(id=questionnaire_id)
        questionnaires = list(qs.order_by('created_at'))
    except (ValueError, TypeError):
        return Response({
            'success': False,
            'error': '问卷 ID 格式无效',
            'error_code': 'INVALID_QUESTIONNAIRE_ID',
        }, status=status.HTTP_400_BAD_REQUEST)

    if questionnaire_id and not questionnaires:
        return Response({
            'success': False,
            'error': '未找到该问卷',
            'error_code': 'QUESTIONNAIRE_NOT_FOUND',
        }, status=status.HTTP_404_NOT_FOUND)

    status_by_section = {}
    if include_progress and client:
        for s in ClientQuestionnaireStatus.objects.filter(
            client=client,
            questionnaire_id__in=[q.id for q in questionnaires],
        ).values('section_id', 'status', 'progress_pct', 'next_unanswered_order'):
            status_by_section[str(s['section_id'])] = {
                'status': s['status'],
                'progress_pct': float(s['progress_pct']) if s['progress_pct'] is not None else None,
                'next_unanswered_order': s['next_unanswered_order'],
            }

    result = []
    for q in questionnaires:
        sections = QuestionnaireSections.objects.filter(
            questionnaire_id=q.id,
            is_active=True,
        ).order_by('order_index')
        section_list = []
        for sec in sections:
            sec_data = {
                'id': str(sec.id),
                'key': sec.key,
                'name': sec.name or '',
                'cn_name': sec.cn_name or sec.name or '',
                'order_index': sec.order_index,
            }
            if include_progress:
                sec_data['progress'] = status_by_section.get(str(sec.id))
            section_list.append(sec_data)
        result.append({
            'questionnaire_id': str(q.id),
            'questionnaire_name': q.cn_name or q.name or '',
            'sections': section_list,
        })

    return Response({
        'success': True,
        'data': result,
    }, status=status.HTTP_200_OK)


def _questionnaire_image_urls(image_ids):
    """批量解析问卷图片 id 为 80px 高度展示 URL，返回 dict: id_str -> url。"""
    if not image_ids:
        return {}
    try:
        from holy_marriage_backend.images.models import CustomImage
        ids_clean = []
        for iid in image_ids:
            if iid is None:
                continue
            try:
                ids_clean.append(str(iid) if hasattr(iid, '__str__') else iid)
            except Exception:
                continue
        if not ids_clean:
            return {}
        images = CustomImage.objects.filter(id__in=ids_clean)
        result = {}
        for img in images:
            try:
                url = img.get_rendition('height-80').url
            except Exception:
                url = img.file.url if getattr(img, 'file', None) else None
            if url:
                result[str(img.id)] = url
        return result
    except Exception:
        return {}


def enrich_question_with_image_urls(q_dict):
    """为管理端题目 dict 添加 prompt_image_url 与 config.options[].image_url（供 GET 使用）。"""
    import copy
    cfg = (q_dict.get('config') or {})
    image_ids = []
    if cfg.get('prompt_image_id'):
        image_ids.append(cfg['prompt_image_id'])
    for o in (cfg.get('options') or []):
        if isinstance(o, dict) and o.get('image_id'):
            image_ids.append(o['image_id'])
    id_to_url = _questionnaire_image_urls(image_ids)
    out = copy.deepcopy(q_dict)
    out['prompt_image_url'] = id_to_url.get(str(cfg.get('prompt_image_id'))) if cfg.get('prompt_image_id') else None
    opts = cfg.get('options') or []
    new_opts = []
    for o in opts:
        ob = copy.deepcopy(o) if isinstance(o, dict) else {'label': o, 'label_en': ''}
        ob['image_url'] = id_to_url.get(str(o.get('image_id'))) if isinstance(o, dict) and o.get('image_id') else None
        new_opts.append(ob)
    out['config'] = dict(cfg)
    out['config']['options'] = new_opts
    return out


def _questions_to_json(questions_queryset):
    """将问题列表转为带 prompt_en/placeholder_en 的 JSON 列表（兼容 DB 列名 type），并解析题目/选项图片 URL。"""
    from django.db import connection
    import copy
    question_ids = [q.id for q in questions_queryset]
    english_data = {}
    if question_ids:
        try:
            with connection.cursor() as cursor:
                placeholders = ','.join(['%s'] * len(question_ids))
                cursor.execute(
                    f'SELECT id, prompt_en, placeholder_en FROM questions WHERE id IN ({placeholders})',
                    question_ids,
                )
                for row in cursor.fetchall():
                    english_data[row[0]] = {'prompt_en': row[1] or '', 'placeholder_en': row[2] or ''}
        except Exception:
            pass
    image_ids = set()
    for q in questions_queryset:
        cfg = q.config or {}
        pid = cfg.get('prompt_image_id')
        if pid:
            image_ids.add(pid)
        for opt in (cfg.get('options') or []):
            if isinstance(opt, dict) and opt.get('image_id'):
                image_ids.add(opt['image_id'])
    id_to_url = _questionnaire_image_urls(list(image_ids))
    out = []
    for q in questions_queryset:
        en = english_data.get(q.id, {'prompt_en': '', 'placeholder_en': ''})
        cfg = q.config or {}
        prompt_image_id = cfg.get('prompt_image_id')
        prompt_image_url = id_to_url.get(str(prompt_image_id)) if prompt_image_id else None
        options = cfg.get('options') or []
        options_with_url = []
        for opt in options:
            o = copy.deepcopy(opt) if isinstance(opt, dict) else {'label': opt, 'label_en': ''}
            if isinstance(opt, dict) and opt.get('image_id'):
                o['image_url'] = id_to_url.get(str(opt['image_id']))
            else:
                o['image_url'] = None
            options_with_url.append(o)
        config_out = dict(cfg)
        if options_with_url is not None:
            config_out['options'] = options_with_url
        out.append({
            'id': str(q.id),
            'questionnaire_id': str(q.questionnaire_id),
            'section_id': str(q.section_id),
            'order_index': q.order_index,
            'prompt': q.prompt,
            'prompt_en': getattr(q, 'prompt_en', None) or en['prompt_en'],
            'prompt_image_url': prompt_image_url,
            'question_type': q.question_type,
            'is_required': q.is_required,
            'placeholder': getattr(q, 'placeholder', None),
            'placeholder_en': getattr(q, 'placeholder_en', None) or en['placeholder_en'],
            'config': config_out,
            'is_active': q.is_active,
        })
    return out


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_questions_by_section(request):
    """
    按章节获取题目列表（仅返回 is_active 的题目），供客户端答题/编辑页使用。
    """
    client, err = get_client_from_request(request)
    if err is not None:
        return err

    section_id = (request.GET.get('section_id') or '').strip()
    if not section_id:
        return Response({
            'success': False,
            'error': '缺少参数 section_id',
            'error_code': 'MISSING_SECTION_ID',
            'detail': '请传入 section_id 查询参数',
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        section = QuestionnaireSections.objects.get(id=section_id)
    except (ValueError, TypeError):
        return Response({
            'success': False,
            'error': 'section_id 格式无效',
            'error_code': 'INVALID_SECTION_ID',
        }, status=status.HTTP_400_BAD_REQUEST)
    except QuestionnaireSections.DoesNotExist:
        return Response({
            'success': False,
            'error': '未找到该章节',
            'error_code': 'SECTION_NOT_FOUND',
        }, status=status.HTTP_404_NOT_FOUND)

    # 仅允许注册问卷的章节（排除期望问卷）
    if section.questionnaire.name == 'expectation_questionnaire':
        return Response({
            'success': False,
            'error': '该章节不属于可填写的注册问卷',
            'error_code': 'SECTION_NOT_ALLOWED',
        }, status=status.HTTP_403_FORBIDDEN)

    questions = Questions.objects.filter(section_id=section_id, is_active=True).order_by('order_index')
    questions_data = _questions_to_json(questions)
    return Response({
        'success': True,
        'section_id': str(section.id),
        'section_key': section.key,
        'section_name': section.cn_name or section.name or '',
        'questions': questions_data,
    }, status=status.HTTP_200_OK)


def _validate_uuid(value, param_name):
    """校验 UUID 字符串，返回 (uuid_str, error_response)。"""
    import uuid as uuid_module
    if not value:
        return None, None
    try:
        uuid_module.UUID(value)
        return value, None
    except (ValueError, TypeError, AttributeError):
        return None, Response({
            'success': False,
            'error': f'{param_name} 格式无效',
            'error_code': f'INVALID_{param_name.upper()}',
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_my_answers(request):
    """
    获取当前客户在指定章节或问卷下的已填答案（仅 is_current=True）。
    """
    client, err = get_client_from_request(request)
    if err is not None:
        return err

    section_id = (request.GET.get('section_id') or '').strip()
    questionnaire_id = (request.GET.get('questionnaire_id') or '').strip()
    if not section_id and not questionnaire_id:
        return Response({
            'success': False,
            'error': '请至少提供 section_id 或 questionnaire_id 之一',
            'error_code': 'MISSING_FILTER',
            'detail': '查询参数 section_id 与 questionnaire_id 不能同时为空',
        }, status=status.HTTP_400_BAD_REQUEST)

    _, err = _validate_uuid(section_id, 'section_id') if section_id else (None, None)
    if err is not None:
        return err
    _, err = _validate_uuid(questionnaire_id, 'questionnaire_id') if questionnaire_id else (None, None)
    if err is not None:
        return err

    filters = {'client_id': client.id, 'is_current': True}
    if section_id:
        filters['section_id'] = section_id
    if questionnaire_id:
        filters['questionnaire_id'] = questionnaire_id

    answers = ClientAnswers.objects.filter(**filters).select_related('question')
    out = []
    for a in answers:
        val = None
        if a.answer_type == 'short_text':
            val = a.text_value
        elif a.answer_type in ('integer', 'range'):
            if a.answer_type == 'range' and a.range_min is not None and a.range_max is not None:
                val = {'min': float(a.range_min), 'max': float(a.range_max)}
            else:
                val = float(a.num_value) if a.num_value is not None else None
        elif a.answer_type in ('single_choice', 'multi_choice'):
            val = a.json_value
        else:
            val = a.text_value or a.num_value
        out.append({
            'question_id': str(a.question_id),
            'answer_type': a.answer_type,
            'value': val,
            'updated_at': a.updated_at.isoformat() if a.updated_at else None,
        })
    return Response({
        'success': True,
        'answers': out,
    }, status=status.HTTP_200_OK)


def _format_answer_display(a):
    """将 ClientAnswers 转为可读字符串，用于期望条件展示。"""
    if a.answer_type == 'short_text':
        return (a.text_value or '').strip() or '—'
    if a.answer_type == 'integer':
        return str(a.num_value) if a.num_value is not None else '—'
    if a.answer_type == 'range':
        if a.range_min is not None and a.range_max is not None:
            return f"{a.range_min} ~ {a.range_max}"
        return str(a.num_value) if a.num_value is not None else '—'
    if a.answer_type in ('single_choice', 'multi_choice'):
        v = a.json_value
        if isinstance(v, list):
            return ', '.join(str(x) for x in v) if v else '—'
        return str(v) if v is not None else '—'
    return (a.text_value or str(a.num_value) or '—').strip()


def _build_expectation_config(config):
    """从 ExpectationQuestionConfig 构建前端用的 expectation_config 对象。"""
    if not config:
        return None
    out = {}
    if config.number_min is not None:
        out['number_min'] = config.number_min
    if config.number_max is not None:
        out['number_max'] = config.number_max
    if config.custom_options:
        out['custom_options'] = config.custom_options
    return out if out else None


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_expectation_criteria(request):
    """
    获取该期望章节下所有期望条件题目及配置；若客户已把某题加入选中区则带上 weight、expectation_value。
    返回：all_criteria（每题含 prompt、prompt_en、question_type、expectation_config），
    选中项带 weight、expectation_value。
    """
    client, err = get_client_from_request(request)
    if err is not None:
        return err

    try:
        expectation_questionnaire = Questionnaires.objects.filter(
            name='expectation_questionnaire',
            is_active=True,
        ).first()
        if not expectation_questionnaire:
            return Response({
                'success': True,
                'all_criteria': [],
                'max_criteria': 5,
            }, status=status.HTTP_200_OK)

        section = QuestionnaireSections.objects.filter(
            questionnaire_id=expectation_questionnaire.id,
        ).order_by('order_index').first()
        if not section:
            return Response({
                'success': True,
                'all_criteria': [],
                'max_criteria': 5,
            }, status=status.HTTP_200_OK)

        refs = ExpectationQuestionReference.objects.filter(
            expectation_section_id=section.id,
        ).order_by('order_index').select_related('referenced_question', 'config')
        if not refs:
            return Response({
                'success': True,
                'all_criteria': [],
                'max_criteria': 5,
            }, status=status.HTTP_200_OK)

        weights_qs = ClientExpectationCriteriaWeight.objects.filter(
            client_id=client.id,
        )
        weight_by_ref = {str(w.expectation_reference_id): w for w in weights_qs}

        all_criteria = []
        for ref in refs:
            q = ref.referenced_question
            prompt = getattr(q, 'prompt', None) or ''
            prompt_en = getattr(q, 'prompt_en', None) or ''
            question_type = getattr(q, 'question_type', None) or ''
            expectation_config = _build_expectation_config(getattr(ref, 'config', None))

            row = {
                'expectation_reference_id': str(ref.id),
                'question_id': str(q.id),
                'prompt': prompt,
                'prompt_en': prompt_en or prompt,
                'question_type': question_type,
                'expectation_config': expectation_config,
            }
            w = weight_by_ref.get(str(ref.id))
            if w is not None:
                row['weight'] = w.weight
                row['expectation_value'] = w.expectation_value
            all_criteria.append(row)

        return Response({
            'success': True,
            'all_criteria': all_criteria,
            'max_criteria': 5,
        }, status=status.HTTP_200_OK)
    except Exception as e:
        logger.exception("client_expectation_criteria: %s", e)
        return api_error_response(
            '服务器处理请求时出错',
            'SERVER_ERROR',
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e) if __debug__ else None,
            request=request,
            view_name='client_expectation_criteria',
        )


@api_view(['PUT'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_expectation_criteria_weights(request):
    """
    保存当前客户选中的期望条件：最多 5 条，每条 expectation_reference_id、weight(1-5)、expectation_value。
    Body: { "criteria": [ { "expectation_reference_id": "<uuid>", "weight": 5, "expectation_value": {...} }, ... ] }
    expectation_value 按题型：integer {"value": n}，range {"min": n, "max": n}，choice {"value": "x"} 或 {"values": ["a","b"]}。
    """
    import uuid as uuid_module

    client, err = get_client_from_request(request)
    if err is not None:
        return err

    if not request.data or not isinstance(request.data, dict):
        return api_error_response(
            '请求体必须为 JSON 对象',
            'INVALID_BODY',
            status.HTTP_400_BAD_REQUEST,
            detail='Content-Type: application/json，body 为 JSON',
            request=request,
            view_name='client_expectation_criteria_weights',
        )

    criteria_payload = request.data.get('criteria')
    if not isinstance(criteria_payload, list):
        return api_error_response(
            '缺少 criteria 数组',
            'MISSING_CRITERIA',
            status.HTTP_400_BAD_REQUEST,
            detail='请求体需包含 "criteria": [ { "expectation_reference_id": "uuid", "weight": 1-5, "expectation_value": {...} }, ... ]',
            request=request,
            view_name='client_expectation_criteria_weights',
        )

    if len(criteria_payload) > 5:
        return api_error_response(
            '最多只能设置 5 条期望条件权重',
            'TOO_MANY_CRITERIA',
            status.HTTP_400_BAD_REQUEST,
            detail=f'当前传入 {len(criteria_payload)} 条',
            request=request,
            view_name='client_expectation_criteria_weights',
        )

    ref_ids = set()
    rows = []
    for i, item in enumerate(criteria_payload):
        if not isinstance(item, dict):
            return api_error_response(
                f'criteria[{i}] 必须是对象',
                'INVALID_ITEM',
                status.HTTP_400_BAD_REQUEST,
                field_errors={'criteria': [f'第 {i + 1} 项应为对象']},
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        ref_id = item.get('expectation_reference_id')
        weight = item.get('weight')
        expectation_value = item.get('expectation_value')
        if not ref_id:
            return api_error_response(
                f'criteria[{i}] 缺少 expectation_reference_id',
                'MISSING_REF_ID',
                status.HTTP_400_BAD_REQUEST,
                field_errors={'criteria': [f'第 {i + 1} 项缺少 expectation_reference_id']},
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        try:
            ref_uuid = uuid_module.UUID(str(ref_id))
        except (ValueError, TypeError):
            return api_error_response(
                f'criteria[{i}] expectation_reference_id 格式无效',
                'INVALID_REF_ID',
                status.HTTP_400_BAD_REQUEST,
                detail=f'期望为 UUID 字符串，收到: {ref_id!r}',
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        if ref_id in ref_ids:
            return api_error_response(
                'criteria 中存在重复的 expectation_reference_id',
                'DUPLICATE_REF_ID',
                status.HTTP_400_BAD_REQUEST,
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        ref_ids.add(ref_id)
        if weight is None or not isinstance(weight, int) or weight < 1 or weight > 5:
            return api_error_response(
                f'criteria[{i}] weight 必须为 1-5 的整数',
                'INVALID_WEIGHT',
                status.HTTP_400_BAD_REQUEST,
                detail=f'当前值: {weight!r}',
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        if expectation_value is not None and not isinstance(expectation_value, dict):
            return api_error_response(
                f'criteria[{i}] expectation_value 必须为对象或省略',
                'INVALID_EXPECTATION_VALUE',
                status.HTTP_400_BAD_REQUEST,
                detail=f'当前类型: {type(expectation_value).__name__}',
                request=request,
                view_name='client_expectation_criteria_weights',
            )
        rows.append((ref_uuid, weight, expectation_value))

    now = timezone.now()
    try:
        ClientExpectationCriteriaWeight.objects.filter(client_id=client.id).delete()
        for ref_uuid, weight, expectation_value in rows:
            ClientExpectationCriteriaWeight.objects.create(
                id=uuid_module.uuid4(),
                client_id=client.id,
                expectation_reference_id=ref_uuid,
                weight=weight,
                expectation_value=expectation_value,
                created_at=now,
                updated_at=now,
            )
    except Exception as e:
        logger.exception("client_expectation_criteria_weights save: %s", e)
        return api_error_response(
            '保存权重失败',
            'SAVE_FAILED',
            status.HTTP_400_BAD_REQUEST,
            detail=str(e),
            request=request,
            view_name='client_expectation_criteria_weights',
        )

    return Response({
        'success': True,
        'message': '权重已保存',
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def client_submit_answers(request):
    """
    提交或更新当前客户在某章节下的答案。
    Body: { "section_id": "<uuid>", "answers": [ { "question_id": "<uuid>", "answer_type": "...", "value": ... } ] }
    value 类型：short_text 为字符串；integer/range 为数字或 { min, max }；single_choice/multi_choice 为选项值或数组。
    """
    import uuid as uuid_module

    client, err = get_client_from_request(request)
    if err is not None:
        return err

    if not request.data or not isinstance(request.data, dict):
        return Response({
            'success': False,
            'error': '请求体必须为 JSON 对象',
            'error_code': 'INVALID_BODY',
        }, status=status.HTTP_400_BAD_REQUEST)

    section_id = (request.data.get('section_id') or '').strip()
    answers_payload = request.data.get('answers')
    if not section_id:
        return Response({
            'success': False,
            'error': '缺少 section_id',
            'error_code': 'MISSING_SECTION_ID',
        }, status=status.HTTP_400_BAD_REQUEST)
    if not isinstance(answers_payload, list):
        return Response({
            'success': False,
            'error': 'answers 必须为数组',
            'error_code': 'INVALID_ANSWERS_FORMAT',
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        section = QuestionnaireSections.objects.get(id=section_id)
    except (ValueError, TypeError):
        return Response({
            'success': False,
            'error': 'section_id 格式无效',
            'error_code': 'INVALID_SECTION_ID',
        }, status=status.HTTP_400_BAD_REQUEST)
    except QuestionnaireSections.DoesNotExist:
        return Response({
            'success': False,
            'error': '未找到该章节',
            'error_code': 'SECTION_NOT_FOUND',
        }, status=status.HTTP_404_NOT_FOUND)

    if section.questionnaire.name == 'expectation_questionnaire':
        return Response({
            'success': False,
            'error': '该章节不属于可填写的注册问卷',
            'error_code': 'SECTION_NOT_ALLOWED',
        }, status=status.HTTP_403_FORBIDDEN)

    questionnaire_id = section.questionnaire_id
    now = timezone.now()
    saved = 0
    errors = []

    for idx, item in enumerate(answers_payload):
        if not isinstance(item, dict):
            errors.append({'index': idx, 'error': '答案项必须为对象', 'error_code': 'INVALID_ANSWER_ITEM'})
            continue
        qid = item.get('question_id')
        atype = item.get('answer_type')
        value = item.get('value')
        if not qid:
            errors.append({'index': idx, 'error': '缺少 question_id', 'error_code': 'MISSING_QUESTION_ID'})
            continue
        try:
            question = Questions.objects.get(id=qid, section_id=section_id, is_active=True)
        except (ValueError, TypeError):
            errors.append({'index': idx, 'question_id': str(qid), 'error': 'question_id 格式无效', 'error_code': 'INVALID_QUESTION_ID'})
            continue
        except Questions.DoesNotExist:
            errors.append({'index': idx, 'question_id': str(qid), 'error': '问题不存在或不属于本章节', 'error_code': 'QUESTION_NOT_FOUND'})
            continue

        qtype = question.question_type
        if atype != qtype:
            errors.append({
                'index': idx,
                'question_id': str(qid),
                'error': f'答案类型与题目类型不一致: 期望 {qtype}',
                'error_code': 'ANSWER_TYPE_MISMATCH',
            })
            continue

        # 解析 value 并写入 ClientAnswers 字段
        text_value = None
        num_value = None
        range_min = None
        range_max = None
        json_value = None

        if atype == 'short_text':
            text_value = str(value).strip() if value is not None else None
        elif atype == 'integer':
            try:
                num_value = float(value) if value is not None else None
            except (TypeError, ValueError):
                errors.append({'index': idx, 'question_id': str(qid), 'error': '整数题答案须为数字', 'error_code': 'INVALID_INTEGER_VALUE'})
                continue
        elif atype == 'range':
            if isinstance(value, dict) and 'min' in value and 'max' in value:
                try:
                    range_min = float(value['min'])
                    range_max = float(value['max'])
                except (TypeError, ValueError):
                    errors.append({'index': idx, 'question_id': str(qid), 'error': '范围题 min/max 须为数字', 'error_code': 'INVALID_RANGE_VALUE'})
                    continue
            else:
                errors.append({'index': idx, 'question_id': str(qid), 'error': '范围题答案须为 { min, max } 对象', 'error_code': 'INVALID_RANGE_FORMAT'})
                continue
        elif atype in ('single_choice', 'multi_choice'):
            json_value = value  # 前端可传选项 value 或 label 数组，后端原样存 JSON
            if not isinstance(json_value, (list, dict, str, int, float)) and json_value is not None:
                errors.append({'index': idx, 'question_id': str(qid), 'error': '选择题答案须为可序列化的 JSON', 'error_code': 'INVALID_CHOICE_VALUE'})
                continue

        # 获取或创建当前答案行（每个 client+question 仅保留一条 is_current=True）
        existing = ClientAnswers.objects.filter(
            client_id=client.id,
            question_id=question.id,
            is_current=True,
        ).first()

        if existing:
            existing.text_value = text_value
            existing.num_value = num_value
            existing.range_min = range_min
            existing.range_max = range_max
            existing.json_value = json_value
            existing.updated_at = now
            existing.save(update_fields=['text_value', 'num_value', 'range_min', 'range_max', 'json_value', 'updated_at'])
            saved += 1
        else:
            # 将同题目的旧 is_current 置为 False
            ClientAnswers.objects.filter(
                client_id=client.id,
                question_id=question.id,
            ).update(is_current=False)
            aid = uuid_module.uuid4()
            ClientAnswers.objects.create(
                id=aid,
                client_id=client.id,
                questionnaire_id=questionnaire_id,
                section_id=section_id,
                question_id=question.id,
                answer_type=atype,
                text_value=text_value,
                num_value=num_value,
                range_min=range_min,
                range_max=range_max,
                json_value=json_value,
                is_current=True,
                created_at=now,
                updated_at=now,
            )
            saved += 1

    # 更新本章节进度：next_unanswered_order、progress_pct、status
    try:
        all_questions = list(
            Questions.objects.filter(section_id=section_id, is_active=True).order_by('order_index')
        )
        if all_questions:
            current_answers = {
                str(a.question_id): a
                for a in ClientAnswers.objects.filter(
                    client_id=client.id,
                    section_id=section_id,
                    is_current=True,
                ).select_related('question')
            }
            next_order = None
            answered_count = 0
            required_ids = {str(q.id) for q in all_questions if q.is_required}
            required_answered = 0
            for q in all_questions:
                a = current_answers.get(str(q.id))
                is_filled = False
                if a:
                    v = a.get_answer_value()
                    if a.answer_type == 'short_text':
                        is_filled = bool(v and str(v).strip())
                    elif a.answer_type in ('integer', 'range'):
                        is_filled = v is not None and (v != '' if isinstance(v, str) else True)
                    elif a.answer_type in ('single_choice', 'multi_choice'):
                        is_filled = v is not None and (len(v) > 0 if isinstance(v, (list, dict)) else True)
                    else:
                        is_filled = v is not None
                if is_filled:
                    answered_count += 1
                    if str(q.id) in required_ids:
                        required_answered += 1
                elif next_order is None:
                    next_order = q.order_index
            total = len(all_questions)
            progress_pct = round((answered_count / total) * 100, 2) if total else 0
            if required_answered >= len(required_ids) and required_ids:
                section_status = 'completed'
            elif answered_count > 0:
                section_status = 'incompleted'
            else:
                section_status = 'not_started'
            status_obj = ClientQuestionnaireStatus.objects.filter(
                client_id=client.id,
                questionnaire_id=questionnaire_id,
                section_id=section_id,
            ).first()
            if status_obj:
                status_obj.status = section_status
                status_obj.next_unanswered_order = next_order
                status_obj.progress_pct = progress_pct
                status_obj.updated_at = now
                status_obj.save(update_fields=['status', 'next_unanswered_order', 'progress_pct', 'updated_at'])
            else:
                status_id = uuid_module.uuid4()
                ClientQuestionnaireStatus.objects.create(
                    id=status_id,
                    client_id=client.id,
                    questionnaire_id=questionnaire_id,
                    section_id=section_id,
                    status=section_status,
                    next_unanswered_order=next_order,
                    progress_pct=progress_pct,
                    created_at=now,
                    updated_at=now,
                )
    except Exception:
        pass  # 进度更新失败不阻塞提交结果

    return Response({
        'success': True,
        'message': f'已保存 {saved} 条答案',
        'saved_count': saved,
        'errors': errors if errors else None,
    }, status=status.HTTP_200_OK)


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


# ---------- 会员付费 Stripe ----------

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def checkout_membership(request):
    """
    创建会员付费 Checkout Session。
    需要客户 Token。body: membership_level (2|3), plan (silver_monthly | silver_yearly | gold_monthly)。
    返回 checkout_url 供前端跳转。
    """
    token_key = get_client_token_from_request(request)
    if not token_key:
        return Response({'success': False, 'error': '需要客户登录'}, status=status.HTTP_401_UNAUTHORIZED)
    try:
        token = ClientToken.objects.get(key=token_key)
        if token.expires_at and token.expires_at < timezone.now():
            return Response({'success': False, 'error': 'Token已过期'}, status=status.HTTP_401_UNAUTHORIZED)
        client = token.client
    except ClientToken.DoesNotExist:
        return Response({'success': False, 'error': '无效Token'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        membership_level = int(request.data.get('membership_level'))
    except (TypeError, ValueError):
        membership_level = None
    plan = (request.data.get('plan') or '').strip()
    if membership_level not in (2, 3):
        return Response({'success': False, 'error': 'membership_level 须为 2(Silver) 或 3(Gold)'}, status=status.HTTP_400_BAD_REQUEST)
    if membership_level == 2 and plan not in ('silver_monthly', 'silver_yearly'):
        return Response({'success': False, 'error': 'Silver 请传 plan: silver_monthly 或 silver_yearly'}, status=status.HTTP_400_BAD_REQUEST)
    if membership_level == 3 and plan not in ('gold_monthly', 'gold_yearly'):
        return Response({'success': False, 'error': 'Gold 请传 plan: gold_monthly 或 gold_yearly'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        from .stripe_service import create_checkout_session
        session = create_checkout_session(client, membership_level, plan)
        return Response({
            'success': True,
            'checkout_url': session.url,
            'session_id': session.id,
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'success': False, 'error': '创建支付失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def confirm_membership(request):
    """
    支付成功页备用：根据 Stripe session_id 同步会员等级。
    Webhook 可能未到达（如本地开发），用户跳转到成功页时带 session_id 调用此接口即可更新数据库。
    需要客户 Token，且 session 的 client_reference_id 必须与当前客户一致。
    """
    token_key = get_client_token_from_request(request)
    if not token_key:
        return Response({'success': False, 'error': '需要客户登录'}, status=status.HTTP_401_UNAUTHORIZED)
    try:
        token = ClientToken.objects.get(key=token_key)
        if token.expires_at and token.expires_at < timezone.now():
            return Response({'success': False, 'error': 'Token已过期'}, status=status.HTTP_401_UNAUTHORIZED)
        client = token.client
    except ClientToken.DoesNotExist:
        return Response({'success': False, 'error': '无效Token'}, status=status.HTTP_401_UNAUTHORIZED)

    session_id = (request.data.get('session_id') or request.query_params.get('session_id') or '').strip()
    if not session_id:
        return Response({'success': False, 'error': '缺少 session_id'}, status=status.HTTP_400_BAD_REQUEST)

    import stripe
    from django.conf import settings
    from .stripe_service import set_membership_after_payment
    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except Exception as e:
        return Response({'success': False, 'error': '无效的 session_id 或 Stripe 请求失败'}, status=status.HTTP_400_BAD_REQUEST)

    if session.get('status') != 'complete':
        return Response({'success': False, 'error': '该支付未完成'}, status=status.HTTP_400_BAD_REQUEST)

    ref_id = session.get('client_reference_id') or (session.get('metadata') or {}).get('client_id')
    if not ref_id or str(client.id) != str(ref_id):
        return Response({'success': False, 'error': '该支付不属于当前账户'}, status=status.HTTP_403_FORBIDDEN)

    metadata = session.get('metadata') or {}
    membership_level = int(metadata.get('membership_level') or 0)
    plan = (metadata.get('plan') or '').strip()
    if membership_level not in (2, 3):
        return Response({'success': False, 'error': '无效的会员信息'}, status=status.HTTP_400_BAD_REQUEST)
    if membership_level == 2 and plan not in ('silver_monthly', 'silver_yearly'):
        plan = 'silver_yearly'
    if membership_level == 3 and plan not in ('gold_monthly', 'gold_yearly'):
        plan = 'gold_monthly'

    subscription_id = session.get('subscription')
    set_membership_after_payment(client, membership_level, plan, subscription_id=subscription_id)
    return Response({'success': True, 'message': '会员已更新'}, status=status.HTTP_200_OK)


from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
@authentication_classes([])
def stripe_webhook(request):
    """Stripe Webhook：处理 checkout.session.completed、invoice.paid、customer.subscription.deleted"""
    from django.conf import settings
    import stripe
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
    webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', None)
    if not webhook_secret:
        return Response({'error': 'Webhook secret not configured'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except ValueError:
        return Response({'error': 'Invalid payload'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': f'Signature verification failed: {e}'}, status=status.HTTP_400_BAD_REQUEST)

    from .stripe_service import set_membership_after_payment

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        client_id = session.get('client_reference_id') or session.get('metadata', {}).get('client_id')
        if not client_id:
            return Response({'received': True})
        try:
            client = Clients.objects.get(id=client_id)
        except Clients.DoesNotExist:
            return Response({'received': True})
        membership_level = int(session.get('metadata', {}).get('membership_level', 0))
        plan = session.get('metadata', {}).get('plan', '')
        subscription_id = session.get('subscription')  # 订阅时有
        set_membership_after_payment(client, membership_level, plan, subscription_id=subscription_id)
        return Response({'received': True})

    if event['type'] == 'invoice.paid':
        # 订阅续费：可在此延长 membership_expires_at；Gold 第 12 次后取消订阅在 subscription.deleted 处理
        invoice = event['data']['object']
        subscription_id = invoice.get('subscription')
        if not subscription_id:
            return Response({'received': True})
        sub = stripe.Subscription.retrieve(subscription_id)
        client_id = sub.metadata.get('client_id')
        if not client_id:
            return Response({'received': True})
        try:
            client = Clients.objects.get(id=client_id)
        except Clients.DoesNotExist:
            return Response({'received': True})
        # 续费成功：延长有效期 1 个月（或 1 年根据产品）
        if client.membership_expires_at and client.membership_expires_at > timezone.now():
            client.membership_expires_at += timedelta(days=30)
        else:
            client.membership_expires_at = timezone.now() + timedelta(days=30)
        client.save(update_fields=['membership_expires_at'])
        return Response({'received': True})

    if event['type'] == 'customer.subscription.deleted':
        sub = event['data']['object']
        client_id = sub.get('metadata', {}).get('client_id')
        if not client_id:
            return Response({'received': True})
        try:
            client = Clients.objects.get(id=client_id)
        except Clients.DoesNotExist:
            return Response({'received': True})
        client.stripe_subscription_id = None
        # 到期自动降为 Brown
        client.membership_level = 1
        client.membership_expires_at = None
        client.pinned_until = None
        client.save(update_fields=['stripe_subscription_id', 'membership_level', 'membership_expires_at', 'pinned_until'])
        return Response({'received': True})

    return Response({'received': True})