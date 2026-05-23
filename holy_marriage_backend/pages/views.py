from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView
from django.views import View
from django.http import Http404, JsonResponse, HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.db.models import Q, Max
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import json
import uuid
import re
import logging
from datetime import datetime
from .models import HomePage, ActivityPage, StaticPage, ContentModule, ActivitiesPage
from .serializers import (
    HomePageSerializer,
    ActivityPageSerializer,
    ActivityPageListSerializer,
    StaticPageSerializer,
    ContentModuleSerializer,
)

# 导入问卷相关模型
from holy_marriage_backend.business.models import (
    Questionnaires, QuestionnaireSections, Questions, Clients, UserClients,
    ExpectationQuestionReference
)
from holy_marriage_backend.business.meeting_questionnaire_constants import MEETING_QUESTIONNAIRE_NAME
from holy_marriage_backend.business.meeting_questionnaire_permissions import (
    ensure_superuser_for_meeting_questionnaire,
    ensure_superuser_for_meeting_question_by_id,
    question_belongs_to_meeting_questionnaire,
)
from holy_marriage_backend.business.models.models import ClientProfiles


class HomeView(LoginRequiredMixin, TemplateView):
    """需要登录的首页视图"""
    template_name = "pages/home.html"
    
    def get_context_data(self, **kwargs):
        """获取问卷数据和客户端数据"""
        context = super().get_context_data(**kwargs)
        
        # 获取所有活跃的注册问卷（排除期望问卷）
        questionnaires = Questionnaires.objects.filter(
            is_active=True
        ).exclude(name='expectation_questionnaire').exclude(
            name=MEETING_QUESTIONNAIRE_NAME
        ).order_by('-updated_at')
        
        questionnaire_data = []
        for questionnaire in questionnaires:
            # 获取问卷的章节
            sections = QuestionnaireSections.objects.filter(
                questionnaire_id=questionnaire.id,
                is_active=True
            ).order_by('order_index')
            
            questionnaire_data.append({
                'questionnaire': questionnaire,
                'sections': sections
            })
        
        context['questionnaire_data'] = questionnaire_data
        context['has_questionnaires'] = len(questionnaire_data) > 0
        
        # 获取期望问卷
        expectation_questionnaire = None
        expectation_section = None
        expectation_questions = []
        
        try:
            # 通过固定名称获取期望问卷
            expectation_questionnaire = Questionnaires.objects.filter(
                name='expectation_questionnaire',
                is_active=True
            ).first()
            
            if expectation_questionnaire:
                # 获取期望问卷的章节（只有一个）
                expectation_section = QuestionnaireSections.objects.filter(
                    questionnaire_id=expectation_questionnaire.id,
                    is_active=True
                ).first()
                
                if expectation_section:
                    # 获取期望问卷的问题引用
                    references = ExpectationQuestionReference.objects.filter(
                        expectation_section_id=expectation_section.id
                    ).select_related('referenced_question').order_by('order_index')
                    
                    # 批量获取英文字段（如果存在）
                    question_ids = [ref.referenced_question_id for ref in references if ref.referenced_question_id]
                    english_data = {}
                    
                    if question_ids:
                        try:
                            from django.db import connection
                            with connection.cursor() as cursor:
                                placeholders = ','.join(['%s'] * len(question_ids))
                                cursor.execute(f"""
                                    SELECT id, prompt_en, placeholder_en 
                                    FROM questions 
                                    WHERE id IN ({placeholders})
                                """, question_ids)
                                for row in cursor.fetchall():
                                    english_data[row[0]] = {
                                        'prompt_en': row[1] or '',
                                        'placeholder_en': row[2] or ''
                                    }
                        except Exception:
                            # 如果字段不存在，使用空值
                            pass
                    
                    # 获取期望条件配置
                    from django.db import connection
                    import json as json_module
                    reference_ids = [str(ref.id) for ref in references]
                    configs_dict = {}
                    
                    if reference_ids:
                        try:
                            with connection.cursor() as cursor:
                                placeholders = ','.join(['%s'] * len(reference_ids))
                                cursor.execute(f"""
                                    SELECT expectation_reference_id, number_min, number_max, custom_options
                                    FROM expectation_question_configs 
                                    WHERE expectation_reference_id IN ({placeholders})
                                """, reference_ids)
                                for row in cursor.fetchall():
                                    custom_options = None
                                    if row[3]:
                                        try:
                                            custom_options = json_module.loads(row[3])
                                        except:
                                            custom_options = None
                                    configs_dict[str(row[0])] = {
                                        'number_min': row[1],
                                        'number_max': row[2],
                                        'custom_options': custom_options
                                    }
                        except Exception:
                            # 如果表不存在或查询失败，忽略
                            pass
                    
                    # 构建问题列表（包含引用的原问题信息）
                    for ref in references:
                        if ref.referenced_question:
                            question = ref.referenced_question
                            q_id = question.id
                            en_data = english_data.get(q_id, {'prompt_en': '', 'placeholder_en': ''})
                            
                            # 获取期望条件配置
                            expectation_config = configs_dict.get(str(ref.id), {})
                            
                            expectation_questions.append({
                                'reference_id': str(ref.id),
                                'order_index': ref.order_index,
                                'question': question,
                                'question_id': str(question.id),
                                'prompt': question.prompt,
                                'prompt_en': en_data['prompt_en'],
                                'question_type': question.question_type,
                                'is_required': question.is_required,
                                'placeholder': getattr(question, 'placeholder', None),
                                'placeholder_en': en_data['placeholder_en'],
                                'config': question.config,
                                'is_active': question.is_active,
                                'expectation_config': expectation_config,  # 期望条件配置
                            })
        except Exception as e:
            # 如果期望问卷不存在或查询出错，不影响主流程
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f'获取期望问卷失败: {e}')
        
        context['expectation_questionnaire'] = expectation_questionnaire
        context['expectation_section'] = expectation_section
        context['expectation_questions'] = expectation_questions
        context['has_expectation_questionnaire'] = expectation_questionnaire is not None

        meeting_questionnaire = Questionnaires.objects.filter(
            name=MEETING_QUESTIONNAIRE_NAME,
            is_active=True,
        ).first()
        meeting_sections = []
        if meeting_questionnaire:
            meeting_sections = list(
                QuestionnaireSections.objects.filter(
                    questionnaire_id=meeting_questionnaire.id,
                    is_active=True,
                ).order_by('order_index')
            )
        context['meeting_questionnaire'] = meeting_questionnaire
        context['meeting_sections'] = meeting_sections
        context['has_meeting_questionnaire'] = meeting_questionnaire is not None

        # 获取筛选参数
        membership_level = self.request.GET.get('membership_level')
        country = self.request.GET.get('country')
        city = self.request.GET.get('city')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        
        # 获取客户端数据（带Profile信息）并分页
        try:
            # #region agent log
            import json as json_module
            import logging
            logger = logging.getLogger(__name__)
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'HomeView.get_context_data:clients_query_start',
                        'message': 'Starting clients query',
                        'data': {
                            'membership_level': membership_level,
                            'country': country,
                            'city': city,
                            'date_from': date_from,
                            'date_to': date_to
                        },
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 获取所有客户端数据并应用筛选
            all_clients = Clients.objects.all()
            
            # #region agent log
            try:
                total_count_before_filter = all_clients.count()
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'HomeView.get_context_data:before_filters',
                        'message': 'Total clients before filters',
                        'data': {'total_count': total_count_before_filter},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 会员等级筛选
            if membership_level:
                try:
                    all_clients = all_clients.filter(membership_level=int(membership_level))
                except (ValueError, TypeError):
                    pass  # 如果转换失败，忽略该筛选条件
            
            # 国家/城市筛选需要通过 ClientProfiles
            # 只有当country或city有实际值时才应用筛选（排除空字符串）
            if (country and country.strip()) or (city and city.strip()):
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'B',
                            'location': 'HomeView.get_context_data:country_city_filter',
                            'message': 'Applying country/city filter',
                            'data': {'country': country, 'city': city},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                
                # 获取符合条件的 profile 的 client_id
                profiles_filter = ClientProfiles.objects.all()
                if country and country.strip():
                    profiles_filter = profiles_filter.filter(country=country.strip())
                if city and city.strip():
                    profiles_filter = profiles_filter.filter(city__icontains=city.strip())
                
                # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
                # 使用client字段获取client的ID（Django会自动使用db_column）
                client_ids = profiles_filter.values_list('client', flat=True)
                client_ids_list = list(client_ids)
                
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'B',
                            'location': 'HomeView.get_context_data:after_profile_filter',
                            'message': 'Client IDs from profile filter',
                            'data': {'client_ids_count': len(client_ids_list), 'client_ids': [str(cid) for cid in client_ids_list[:5]]},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                
                # 只有当有匹配的client_ids时才应用过滤
                # 如果client_ids为空，说明没有匹配的profile，应该返回空结果
                if client_ids_list:
                    all_clients = all_clients.filter(id__in=client_ids_list)
                else:
                    # 如果没有匹配的profile，返回空查询集
                    all_clients = all_clients.none()
            
            # 注册日期筛选
            if date_from:
                try:
                    date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
                    all_clients = all_clients.filter(created_at__date__gte=date_from_obj)
                except (ValueError, TypeError):
                    pass  # 如果日期格式错误，忽略该筛选条件
            
            if date_to:
                try:
                    date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
                    all_clients = all_clients.filter(created_at__date__lte=date_to_obj)
                except (ValueError, TypeError):
                    pass  # 如果日期格式错误，忽略该筛选条件
            
            # 排序
            all_clients = all_clients.order_by('-created_at')
            
            # #region agent log
            try:
                total_count_after_filters = all_clients.count()
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'HomeView.get_context_data:after_filters',
                        'message': 'Total clients after all filters',
                        'data': {'total_count': total_count_after_filters},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 创建分页器，每页10条
            paginator = Paginator(all_clients, 10)
            page = self.request.GET.get('page', 1)
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'C',
                        'location': 'HomeView.get_context_data:before_pagination',
                        'message': 'Before pagination',
                        'data': {'page': page, 'total_pages': paginator.num_pages, 'total_count': paginator.count},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            try:
                clients_page = paginator.page(page)
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'C',
                            'location': 'HomeView.get_context_data:pagination_success',
                            'message': 'Pagination successful',
                            'data': {'page': page, 'clients_in_page': len(clients_page)},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
            except PageNotAnInteger as e:
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'C',
                            'location': 'HomeView.get_context_data:pagination_page_not_integer',
                            'message': 'PageNotAnInteger exception',
                            'data': {'page': page, 'error': str(e)},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                clients_page = paginator.page(1)
            except EmptyPage as e:
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'C',
                            'location': 'HomeView.get_context_data:pagination_empty_page',
                            'message': 'EmptyPage exception',
                            'data': {'page': page, 'total_pages': paginator.num_pages, 'error': str(e)},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                clients_page = paginator.page(paginator.num_pages)
            
            # #region agent log
            try:
                page_client_count = len(clients_page) if clients_page else 0
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'C',
                        'location': 'HomeView.get_context_data:after_pagination',
                        'message': 'After pagination',
                        'data': {'page_client_count': page_client_count},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 批量获取当前页的 profile
            client_ids = [client.id for client in clients_page]
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'D',
                        'location': 'HomeView.get_context_data:before_profile_query',
                        'message': 'Client IDs for profile query',
                        'data': {'client_ids_count': len(client_ids), 'client_ids': [str(cid) for cid in client_ids[:5]]},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
            # 使用client字段查询（Django会自动使用db_column）
            try:
                profiles_queryset = ClientProfiles.objects.filter(client__in=client_ids)
                profiles_dict = {
                    profile.pk: profile  # profile.pk就是client_id（因为client是主键）
                    for profile in profiles_queryset
                }
            except Exception as profile_error:
                # #region agent log
                try:
                    import traceback
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'D',
                            'location': 'HomeView.get_context_data:profile_query_error',
                            'message': 'Error querying ClientProfiles',
                            'data': {
                                'error_type': type(profile_error).__name__,
                                'error_message': str(profile_error),
                                'client_ids_count': len(client_ids),
                                'error_trace': traceback.format_exc()[:500]
                            },
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                # 如果查询失败，使用空字典，客户列表仍然可以显示（只是没有profile信息）
                profiles_dict = {}
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'D',
                        'location': 'HomeView.get_context_data:after_profile_query',
                        'message': 'Profiles found',
                        'data': {'profiles_count': len(profiles_dict)},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            clients_list = []
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'E',
                        'location': 'HomeView.get_context_data:before_building_list',
                        'message': 'Before building clients_list',
                        'data': {
                            'clients_page_count': len(clients_page) if clients_page else 0,
                            'profiles_dict_count': len(profiles_dict)
                        },
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            for idx, client in enumerate(clients_page):
                try:
                    profile = profiles_dict.get(client.id)
                    
                    # #region agent log
                    if idx < 2:  # 只记录前2个客户
                        try:
                            with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                                f.write(json_module.dumps({
                                    'sessionId': 'debug-session',
                                    'runId': 'run1',
                                    'hypothesisId': 'E',
                                    'location': 'HomeView.get_context_data:processing_client',
                                    'message': 'Processing client',
                                    'data': {
                                        'client_id': str(client.id),
                                        'client_name': (client.first_name or '') + ' ' + (client.last_name or '') if (client.first_name or client.last_name) else None,
                                        'client_email': client.email,
                                        'profile_found': profile is not None
                                    },
                                    'timestamp': int(__import__('time').time() * 1000)
                                }) + '\n')
                        except: pass
                    # #endregion
                    
                    # 获取负责人信息（从 other_info 的 coordinator）
                    coordinator = None
                    if profile and profile.other_info:
                        coordinator_id = profile.other_info.get('coordinator')
                        if coordinator_id:
                            # 获取负责人用户信息
                            try:
                                from holy_marriage_backend.users.models import User
                                coordinator_user = User.objects.filter(id=coordinator_id, is_active=True).first()
                                if coordinator_user:
                                    coordinator = {
                                        'id': coordinator_user.id,
                                        'name': coordinator_user.name or coordinator_user.email,
                                        'email': coordinator_user.email
                                    }
                            except Exception as coord_error:
                                # #region agent log
                                try:
                                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                                        f.write(json_module.dumps({
                                            'sessionId': 'debug-session',
                                            'runId': 'run1',
                                            'hypothesisId': 'E',
                                            'location': 'HomeView.get_context_data:coordinator_error',
                                            'message': 'Error getting coordinator',
                                            'data': {'error': str(coord_error)},
                                            'timestamp': int(__import__('time').time() * 1000)
                                        }) + '\n')
                                except: pass
                                # #endregion
                                pass
                    
                    # 获取客户名称：优先使用 first_name + last_name，否则使用 email
                    client_name = None
                    if client.first_name or client.last_name:
                        client_name = f"{client.first_name or ''} {client.last_name or ''}".strip()
                    if not client_name:
                        client_name = client.email or '未命名'
                    
                    clients_list.append({
                        'id': str(client.id),
                        'name': client_name,
                        'age': profile.age if profile else None,
                        'gender': profile.gender if profile else None,
                        'income': float(profile.income) if profile and profile.income else None,
                        'country': profile.country if profile else None,
                        'city': profile.city if profile else None,
                        'membership_level': client.membership_level if hasattr(client, 'membership_level') else None,
                        'coordinator': coordinator,
                        'created_at': client.created_at,
                    })
                except Exception as client_error:
                    # #region agent log
                    try:
                        import traceback
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'E',
                                'location': 'HomeView.get_context_data:client_processing_error',
                                'message': 'Error processing client',
                                'data': {
                                    'client_id': str(client.id) if hasattr(client, 'id') else 'unknown',
                                    'error': str(client_error),
                                    'error_trace': traceback.format_exc()[:500]
                                },
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    continue  # 跳过有问题的客户，继续处理下一个
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'E',
                        'location': 'HomeView.get_context_data:clients_list_built',
                        'message': 'Clients list built',
                        'data': {'clients_list_count': len(clients_list)},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'E',
                        'location': 'HomeView.get_context_data:before_setting_context',
                        'message': 'Before setting context',
                        'data': {
                            'clients_list_count': len(clients_list),
                            'clients_page_exists': clients_page is not None,
                            'clients_page_count': len(clients_page) if clients_page else 0
                        },
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            context['clients'] = clients_list
            context['clients_page'] = clients_page  # 分页对象
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'E',
                        'location': 'HomeView.get_context_data:after_setting_clients',
                        'message': 'After setting clients in context',
                        'data': {
                            'context_clients_count': len(context.get('clients', [])),
                            'context_clients_page_exists': context.get('clients_page') is not None
                        },
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 获取所有国家列表（用于筛选下拉框）
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'G',
                        'location': 'HomeView.get_context_data:before_countries_query',
                        'message': 'Before countries query',
                        'data': {},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            countries = ClientProfiles.objects.exclude(country__isnull=True).exclude(country='').values_list('country', flat=True).distinct().order_by('country')
            context['countries'] = list(countries)
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'G',
                        'location': 'HomeView.get_context_data:after_countries_query',
                        'message': 'After countries query',
                        'data': {'countries_count': len(context.get('countries', []))},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 获取所有用户列表（用于选择负责人）
            from holy_marriage_backend.users.models import User
            all_users_raw = User.objects.filter(is_active=True).values('id', 'name', 'email')
            all_users_list = []
            for user in all_users_raw:
                all_users_list.append({
                    'id': user['id'],
                    'name': user['name'] or '',
                    'email': user['email']
                })
            context['all_users'] = all_users_list
            
            # 用户表格列配置（用于负责人选择模态框）
            context['user_columns'] = [
                {'label': '用户信息', 'width': '300px'},
                {'label': '操作', 'width': '100px'},
            ]
            
            # 传递当前筛选参数
            context['current_filters'] = {
                'membership_level': membership_level or '',
                'country': country or '',
                'city': city or '',
                'date_from': date_from or '',
                'date_to': date_to or '',
            }
            
            # 构建筛选查询字符串（用于分页器保留筛选参数）
            filter_params = []
            for key, value in self.request.GET.items():
                if key != 'page' and value:
                    filter_params.append(f"{key}={value}")
            context['filter_query_string'] = '&'.join(filter_params)
            
        except Exception as e:
            # #region agent log
            try:
                import traceback
                error_trace = traceback.format_exc()
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'F',
                        'location': 'HomeView.get_context_data:exception',
                        'message': 'Exception in clients query',
                        'data': {
                            'error_type': type(e).__name__,
                            'error_message': str(e),
                            'error_trace': error_trace[:500]
                        },
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 如果出错，至少提供空列表
            context['clients'] = []
            context['clients_page'] = None
            context['countries'] = []
            context['all_users'] = []
            context['user_columns'] = []
            context['current_filters'] = {}
            context['filter_query_string'] = ''
        
        # 配置客户表格列（确保总是有值）
        context['client_columns'] = [
            {'label': '姓名', 'width': '150px'},
            {'label': '年龄', 'width': '80px'},
            {'label': '性别', 'width': '80px'},
            {'label': '收入', 'width': '120px'},
            {'label': '会员等级', 'width': '100px'},
            {'label': '国家', 'width': '120px'},
            {'label': '城市', 'width': '120px'},
            {'label': '注册日期', 'width': '180px'},
            {'label': '负责人', 'width': '150px'},
            {'label': '笔记', 'width': '120px'},
        ]
        
        # 统计数据
        try:
            total_clients = Clients.objects.count()
        except Exception:
            total_clients = 0
        
        # 计算当前用户负责的客户数量并获取客户列表
        try:
            current_user_id = self.request.user.id
            from django.db import connection
            
            # 获取当前用户负责的所有客户ID
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT client_id 
                    FROM user_clients 
                    WHERE user_id = %s
                    ORDER BY assigned_at DESC
                """, [current_user_id])
                client_ids = [row[0] for row in cursor.fetchall()]
            
            coordinator_clients_count = len(client_ids)
            
            # 批量获取客户信息
            my_clients_list = []
            if client_ids:
                clients = Clients.objects.filter(id__in=client_ids).select_related('avatar')
                # 获取所有头像ID
                avatar_ids = [c.avatar_id for c in clients if c.avatar_id]
                avatars_dict = {}
                if avatar_ids:
                    from holy_marriage_backend.images.models import CustomImage
                    avatars = CustomImage.objects.filter(id__in=avatar_ids)
                    for avatar in avatars:
                        avatars_dict[avatar.id] = avatar
                
                for client in clients:
                    # 获取客户头像URL
                    avatar_url = None
                    if client.avatar_id and client.avatar_id in avatars_dict:
                        try:
                            avatar = avatars_dict[client.avatar_id]
                            # 获取头像的URL（使用Wagtail的图片服务）
                            avatar_url = avatar.get_rendition('fill-100x100').url
                        except Exception:
                            pass
                    
                    my_clients_list.append({
                        'id': str(client.id),
                        # 获取客户名称：优先使用 first_name + last_name，否则使用 email
                        'name': (f"{client.first_name or ''} {client.last_name or ''}".strip() if (client.first_name or client.last_name) else None) or client.email or '未命名',
                        'avatar_url': avatar_url,
                    })
            context['my_clients'] = my_clients_list
        except Exception as e:
            coordinator_clients_count = 0
            context['my_clients'] = []
            # 在调试模式下记录错误
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error getting my clients: {e}")
                traceback.print_exc()
        
        context['stats'] = [
            {
                'title': '总客户数',
                'value': total_clients,
                'icon': 'fa-users',
                'icon_bg_color': 'rgba(102, 126, 234, 0.1)',
                'icon_color': '#667eea',
            },
            {
                'title': '今日访问',
                'value': '--',
                'icon': 'fa-chart-line',
                'icon_bg_color': 'rgba(72, 187, 120, 0.1)',
                'icon_color': '#48bb78',
            },
            {
                'title': '活跃问卷',
                'value': len(questionnaire_data),
                'icon': 'fa-clipboard-check',
                'icon_bg_color': 'rgba(66, 153, 225, 0.1)',
                'icon_color': '#4299e1',
            },
            {
                'title': '负责客户数',
                'value': coordinator_clients_count,
                'icon': 'fa-user-tie',
                'icon_bg_color': 'rgba(237, 137, 54, 0.1)',
                'icon_color': '#ed8936',
            },
        ]
        
        return context


class HomePageViewSet(viewsets.ReadOnlyModelViewSet):
    """首页API - 只读"""
    queryset = HomePage.objects.none()  # 占位符，实际查询在 get_queryset 中
    serializer_class = HomePageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'hero_title', 'hero_subtitle']
    ordering_fields = ['first_published_at', 'last_published_at']
    ordering = ['-first_published_at']
    
    def get_queryset(self):
        return HomePage.objects.live().public()


class ActivityPageViewSet(viewsets.ReadOnlyModelViewSet):
    """活动页面API - 只读"""
    queryset = ActivityPage.objects.none()  # 占位符，实际查询在 get_queryset 中
    serializer_class = ActivityPageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activity_type']
    search_fields = ['title', 'title_en', 'summary', 'location']
    ordering_fields = ['start_date', 'first_published_at']
    ordering = ['-start_date']

    def get_serializer_class(self):
        if self.action == 'list':
            return ActivityPageListSerializer
        return ActivityPageSerializer

    def get_queryset(self):
        return ActivityPage.objects.live().public().select_related('cover_image')


class StaticPageViewSet(viewsets.ReadOnlyModelViewSet):
    """静态页面API - 只读"""
    queryset = StaticPage.objects.none()  # 占位符，实际查询在 get_queryset 中
    serializer_class = StaticPageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['first_published_at', 'last_published_at']
    ordering = ['-first_published_at']
    
    def get_queryset(self):
        return StaticPage.objects.live().public()


class ContentModuleViewSet(viewsets.ReadOnlyModelViewSet):
    """内容模块API - 只读"""
    queryset = ContentModule.objects.none()  # 占位符，实际查询在 get_queryset 中
    serializer_class = ContentModuleSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return ContentModule.objects.filter(is_active=True)


class ActivityPageDetailView(DetailView):
    """活动页面详情视图 - 支持中英文切换"""
    model = ActivityPage
    template_name = "pages/activity_page.html"
    context_object_name = "page"
    slug_field = "activity_id"
    slug_url_kwarg = "activity_id"
    
    def get_object(self, queryset=None):
        """根据activity_id获取对象"""
        activity_id = self.kwargs.get(self.slug_url_kwarg)
        if activity_id is None:
            raise AttributeError(
                "Generic detail view %s must be called with either an object "
                "pk or a slug in the URLconf." % self.__class__.__name__
            )
        
        if queryset is None:
            queryset = self.get_queryset()
        
        try:
            # 获取已发布的活动页面
            obj = queryset.live().public().get(**{self.slug_field: activity_id})
        except self.model.DoesNotExist:
            raise Http404("No %s found matching the query" % self.model._meta.verbose_name)
        
        return obj
    
    def get_context_data(self, **kwargs):
        """添加语言上下文与前端站点地址（活动购票跳转）"""
        from django.conf import settings

        context = super().get_context_data(**kwargs)
        lang = self.request.GET.get("lang", self.request.GET.get("language", ""))
        if lang in ("en", "zh"):
            context["language"] = lang
        else:
            context["language"] = self.kwargs.get("language", "zh")
        context["frontend_base_url"] = getattr(
            settings, "FRONTEND_BASE_URL", "http://localhost:3000"
        ).rstrip("/")
        return context


class StaticPageDetailView(DetailView):
    """静态页面详情视图 - 支持中英文切换"""
    model = StaticPage
    template_name = "pages/static_page.html"
    context_object_name = "page"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    
    def get_object(self, queryset=None):
        """根据slug获取对象"""
        slug = self.kwargs.get(self.slug_url_kwarg)
        if slug is None:
            raise AttributeError(
                "Generic detail view %s must be called with either an object "
                "pk or a slug in the URLconf." % self.__class__.__name__
            )
        
        if queryset is None:
            queryset = self.get_queryset()
        
        try:
            # 获取已发布的静态页面
            obj = queryset.live().public().get(**{self.slug_field: slug})
        except self.model.DoesNotExist:
            raise Http404("No %s found matching the query" % self.model._meta.verbose_name)
        
        return obj
    
    def get_context_data(self, **kwargs):
        """添加语言上下文"""
        context = super().get_context_data(**kwargs)
        
        # 通过URL参数判定语言，例如 ?lang=en 或 ?language=en
        language = self.request.GET.get('lang', self.request.GET.get('language', 'zh'))
        if language not in ['zh', 'en']:
            language = 'zh'  # 默认中文
            
        context['language'] = language
        return context


class ActivitiesPageDetailView(DetailView):
    """活动列表页面详情视图 - 支持中英文切换"""
    model = ActivitiesPage
    template_name = "pages/activities_page.html"
    context_object_name = "page"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    
    def get_object(self, queryset=None):
        """根据slug获取对象"""
        slug = self.kwargs.get(self.slug_url_kwarg)
        if slug is None:
            raise AttributeError(
                "Generic detail view %s must be called with either an object "
                "pk or a slug in the URLconf." % self.__class__.__name__
            )
        
        if queryset is None:
            queryset = self.get_queryset()
        
        try:
            # 获取已发布的活动列表页面
            obj = queryset.live().public().get(**{self.slug_field: slug})
        except self.model.DoesNotExist:
            raise Http404("No %s found matching the query" % self.model._meta.verbose_name)
        
        return obj
    
    def get_context_data(self, **kwargs):
        """添加语言上下文和活动数据"""
        context = super().get_context_data(**kwargs)
        context['language'] = self.kwargs.get('language', 'zh')  # 默认为中文
        
        # 添加活动数据
        page = self.get_object()
        context['future_activities'] = page.get_future_activities()
        context['past_activities'] = page.get_past_activities()
        context['all_activities'] = page.get_all_activities()
        
        return context


class QuestionsManagementView(LoginRequiredMixin, TemplateView):
    """问题管理页面视图"""
    template_name = "pages/questions_management.html"

    def dispatch(self, request, *args, **kwargs):
        from django.core.exceptions import PermissionDenied

        section_id = kwargs.get('section_id')
        try:
            sec = QuestionnaireSections.objects.select_related('questionnaire').get(id=section_id)
            if sec.questionnaire.name == MEETING_QUESTIONNAIRE_NAME and not request.user.is_superuser:
                raise PermissionDenied('客户会议问卷仅超级管理员可在后台编辑题目')
        except QuestionnaireSections.DoesNotExist:
            pass
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 获取section ID
        section_id = self.kwargs.get('section_id')
        
        try:
            # 获取section
            section = QuestionnaireSections.objects.get(id=section_id)
            context['section'] = section
            context['is_meeting_questionnaire'] = (
                section.questionnaire.name == MEETING_QUESTIONNAIRE_NAME
            )
            
            # 获取该section下的所有问题
            # 使用 values() 来避免查询不存在的字段
            questions = Questions.objects.filter(section_id=section_id).order_by('order_index').values(
                'id', 'order_index', 'prompt', 'question_type', 'is_required', 
                'placeholder', 'config', 'is_active'
            )
            # 转换为列表以便模板使用
            questions_list = []
            for q in questions:
                questions_list.append({
                    'id': q['id'],
                    'order_index': q['order_index'],
                    'prompt': q['prompt'],
                    'question_type': q['question_type'],
                    'is_required': q['is_required'],
                    'placeholder': q.get('placeholder'),
                    'config': q.get('config', {}),
                    'is_active': q['is_active'],
                    'data_attrs': f'data-question-id="{q["id"]}"',  # 添加数据属性用于JavaScript
                })
            context['questions'] = questions_list
            
            # 配置表格列
            context['columns'] = [
                {'label': '#', 'width': '50px'},
                {'label': '问题内容'},
                {'label': '类型', 'width': '120px'},
                {'label': '必填', 'width': '80px'},
                {'label': '选项数', 'width': '100px'},
                {'label': '状态', 'width': '80px'},
                {'label': '操作', 'width': '120px'},
            ]
            
        except QuestionnaireSections.DoesNotExist:
            context['section'] = None
            context['questions'] = []
            context['is_meeting_questionnaire'] = False
            # 即使没有section，也提供columns配置以避免模板错误
            context['columns'] = [
                {'label': '#', 'width': '50px'},
                {'label': '问题内容'},
                {'label': '类型', 'width': '120px'},
                {'label': '必填', 'width': '80px'},
                {'label': '选项数', 'width': '100px'},
                {'label': '状态', 'width': '80px'},
                {'label': '操作', 'width': '120px'},
            ]
        
        return context


class MeetingQuestionnaireSectionCreateView(LoginRequiredMixin, View):
    """超级管理员：为客户会议问卷新增章节模板。"""

    def post(self, request, *args, **kwargs):
        from django.shortcuts import redirect
        from django.contrib import messages
        from django.utils import timezone
        from django.core.exceptions import PermissionDenied

        if not request.user.is_superuser:
            raise PermissionDenied('仅超级管理员可新增客户会议问卷章节')

        cn_name = (request.POST.get('cn_name') or '').strip()
        name_en = (request.POST.get('name_en') or '').strip()
        if not cn_name:
            messages.error(request, '请填写章节中文名称')
            return redirect('pages:home')

        qn = Questionnaires.objects.filter(name=MEETING_QUESTIONNAIRE_NAME).first()
        if not qn:
            messages.error(
                request,
                '客户会议问卷记录不存在，请执行 database/meeting_questionnaire.sql 或先在库中创建该问卷。',
            )
            return redirect('pages:home')

        max_order = (
            QuestionnaireSections.objects.filter(questionnaire_id=qn.id).aggregate(
                m=Max('order_index')
            )['m']
            or 0
        )

        key = f'meeting_tpl_{uuid.uuid4().hex}'
        tries = 0
        while QuestionnaireSections.objects.filter(questionnaire_id=qn.id, key=key).exists():
            key = f'meeting_tpl_{uuid.uuid4().hex}'
            tries += 1
            if tries > 10:
                messages.error(request, '生成章节 key 失败，请重试')
                return redirect('pages:home')

        now = timezone.now()
        try:
            QuestionnaireSections.objects.create(
                id=uuid.uuid4(),
                questionnaire=qn,
                key=key,
                name=name_en or cn_name,
                cn_name=cn_name,
                order_index=max_order + 1,
                is_active=True,
                created_at=now,
                updated_at=now,
            )
            messages.success(request, '新的会议模板章节已创建，可点击进入维护题目。')
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.exception('创建会议问卷章节失败: %s', e)
            messages.error(request, f'创建失败: {e}')

        return redirect('pages:home')


class MeetingQuestionnaireSectionDeleteView(LoginRequiredMixin, View):
    """超级管理员：停用客户会议问卷章节（软删除，不做物理删除）。"""

    def post(self, request, section_id, *args, **kwargs):
        from django.shortcuts import redirect, get_object_or_404
        from django.contrib import messages
        from django.utils import timezone
        from django.core.exceptions import PermissionDenied

        if not request.user.is_superuser:
            raise PermissionDenied('仅超级管理员可删除客户会议问卷章节')

        sec = get_object_or_404(QuestionnaireSections, id=section_id)
        if sec.questionnaire.name != MEETING_QUESTIONNAIRE_NAME:
            messages.error(request, '该章节不属于客户会议问卷')
            return redirect('pages:home')

        sec.is_active = False
        sec.updated_at = timezone.now()
        sec.save(update_fields=['is_active', 'updated_at'])
        messages.success(request, '该章节模板已停用，客户笔记下拉中不再显示；历史笔记数据仍保留。')
        return redirect('pages:home')


class QuestionAPIView(LoginRequiredMixin, View):
    """问题管理 API 视图 - 支持 GET, POST, PUT, DELETE"""
    
    def get(self, request, question_id=None):
        """获取问题列表或单个问题"""
        try:
            if question_id:
                # 获取单个问题 - 使用 values() 来避免查询不存在的字段
                question = Questions.objects.filter(id=question_id).values(
                    'id', 'questionnaire_id', 'section_id', 'order_index', 
                    'prompt', 'question_type', 'is_required', 'placeholder', 
                    'config', 'is_active'
                ).first()
                
                if not question:
                    return JsonResponse({'error': '问题不存在'}, status=404)
                
                # 尝试获取英文字段（如果存在）
                prompt_en = ''
                placeholder_en = ''
                try:
                    # 使用 raw SQL 查询来检查字段是否存在
                    from django.db import connection
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            SELECT prompt_en, placeholder_en 
                            FROM questions 
                            WHERE id = %s
                        """, [question_id])
                        row = cursor.fetchone()
                        if row:
                            prompt_en = row[0] or ''
                            placeholder_en = row[1] or ''
                except Exception:
                    # 如果字段不存在或查询失败，使用空字符串
                    pass
                from holy_marriage_backend.business.api.views import enrich_question_with_image_urls
                payload = {
                    'id': str(question['id']),
                    'questionnaire': str(question['questionnaire_id']),
                    'section': str(question['section_id']),
                    'order_index': question['order_index'],
                    'prompt': question['prompt'],
                    'prompt_en': prompt_en,
                    'question_type': question['question_type'],
                    'is_required': question['is_required'],
                    'placeholder': question.get('placeholder'),
                    'placeholder_en': placeholder_en,
                    'config': question.get('config', {}),
                    'is_active': question['is_active'],
                }
                payload = enrich_question_with_image_urls(payload)
                return JsonResponse(payload)
            else:
                # 获取问题列表（按section过滤） - 使用 values() 来避免查询不存在的字段
                section_id = request.GET.get('section_id')
                if section_id:
                    questions = Questions.objects.filter(section_id=section_id).order_by('order_index').values(
                        'id', 'questionnaire_id', 'section_id', 'order_index', 
                        'prompt', 'question_type', 'is_required', 'placeholder', 
                        'config', 'is_active'
                    )
                else:
                    questions = Questions.objects.all().order_by('order_index').values(
                        'id', 'questionnaire_id', 'section_id', 'order_index', 
                        'prompt', 'question_type', 'is_required', 'placeholder', 
                        'config', 'is_active'
                    )
                
                questions_data = []
                # 批量获取英文字段（如果存在）
                question_ids = [q['id'] for q in questions]
                english_data = {}
                
                if question_ids:
                    try:
                        from django.db import connection
                        with connection.cursor() as cursor:
                            placeholders = ','.join(['%s'] * len(question_ids))
                            cursor.execute(f"""
                                SELECT id, prompt_en, placeholder_en 
                                FROM questions 
                                WHERE id IN ({placeholders})
                            """, question_ids)
                            for row in cursor.fetchall():
                                english_data[row[0]] = {
                                    'prompt_en': row[1] or '',
                                    'placeholder_en': row[2] or ''
                                }
                    except Exception:
                        # 如果字段不存在，使用空值
                        pass
                
                from holy_marriage_backend.business.api.views import enrich_question_with_image_urls
                for question in questions:
                    q_id = question['id']
                    en_data = english_data.get(q_id, {'prompt_en': '', 'placeholder_en': ''})
                    q_dict = {
                        'id': str(question['id']),
                        'questionnaire': str(question['questionnaire_id']),
                        'section': str(question['section_id']),
                        'order_index': question['order_index'],
                        'prompt': question['prompt'],
                        'prompt_en': en_data['prompt_en'],
                        'question_type': question['question_type'],
                        'is_required': question['is_required'],
                        'placeholder': question.get('placeholder'),
                        'placeholder_en': en_data['placeholder_en'],
                        'config': question.get('config', {}),
                        'is_active': question['is_active'],
                    }
                    questions_data.append(enrich_question_with_image_urls(q_dict))
                
                return JsonResponse(questions_data, safe=False)
        except Questions.DoesNotExist:
            return JsonResponse({'error': '问题不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def post(self, request):
        """创建新问题"""
        # #region agent log
        import json as json_module
        import logging
        try:
            with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                f.write(json_module.dumps({
                    'sessionId': 'debug-session',
                    'runId': 'run1',
                    'hypothesisId': 'F',
                    'location': 'QuestionAPIView.post:entry',
                    'message': 'POST request received',
                    'data': {},
                    'timestamp': int(__import__('time').time() * 1000)
                }) + '\n')
        except: pass
        # #endregion
        
        try:
            data = json.loads(request.body)
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'F',
                        'location': 'QuestionAPIView.post:data_parsed',
                        'message': 'Request data parsed',
                        'data': {'question_type': data.get('question_type'), 'has_config': 'config' in data, 'config': data.get('config')},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            qn_row = Questionnaires.objects.filter(id=data.get('questionnaire')).values('name').first()
            is_meeting_q = bool(qn_row and qn_row['name'] == MEETING_QUESTIONNAIRE_NAME)

            # 验证必需字段（客户会议问卷不要求英文题干）
            required_fields = ['questionnaire', 'section', 'prompt', 'question_type', 'order_index']
            if not is_meeting_q:
                required_fields.insert(3, 'prompt_en')
            for field in required_fields:
                if field not in data:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:missing_field',
                                'message': 'Missing required field',
                                'data': {'field': field, 'data_keys': list(data.keys())},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': f'缺少必需字段: {field}'}, status=400)
                # 对于字符串字段，检查是否为空字符串
                if field in ['prompt', 'prompt_en'] and not data.get(field):
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:empty_field',
                                'message': 'Empty required field',
                                'data': {'field': field},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': f'字段 {field} 不能为空'}, status=400)

            resp = ensure_superuser_for_meeting_questionnaire(request, data.get('questionnaire'))
            if resp:
                return resp

            # 验证配置数据
            question_type = data.get('question_type')
            config = data.get('config', {}) or {}
            if not isinstance(config, dict):
                config = {}
            if data.get('prompt_image_id'):
                config = dict(config)
                config['prompt_image_id'] = data['prompt_image_id']
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'F',
                        'location': 'QuestionAPIView.post:before_config_validation',
                        'message': 'Before config validation',
                        'data': {'question_type': question_type, 'config': config, 'config_type': type(config).__name__},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            if question_type == 'integer':
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'F',
                            'location': 'QuestionAPIView.post:integer_validation_start',
                            'message': 'Starting integer validation',
                            'data': {'config': config, 'is_dict': isinstance(config, dict), 'has_min': 'min' in config, 'has_max': 'max' in config},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                
                # 验证整数配置
                if not isinstance(config, dict):
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:integer_not_dict',
                                'message': 'Config is not a dict',
                                'data': {'config': config, 'config_type': type(config).__name__},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': '整数类型的config必须是对象'}, status=400)
                if 'min' not in config or 'max' not in config:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:integer_missing_minmax',
                                'message': 'Missing min or max in config',
                                'data': {'config': config, 'has_min': 'min' in config, 'has_max': 'max' in config},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': '整数类型必须提供最小值和最大值'}, status=400)
                if config.get('min') is None or config.get('max') is None:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:integer_null_minmax',
                                'message': 'Min or max is None',
                                'data': {'min': config.get('min'), 'max': config.get('max')},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': '最小值和最大值不能为空'}, status=400)
                try:
                    min_val = int(config['min'])
                    max_val = int(config['max'])
                    
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:integer_parsed',
                                'message': 'Integer values parsed',
                                'data': {'min_val': min_val, 'max_val': max_val, 'min_raw': config['min'], 'max_raw': config['max']},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    
                    if min_val >= max_val:
                        # #region agent log
                        try:
                            with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                                f.write(json_module.dumps({
                                    'sessionId': 'debug-session',
                                    'runId': 'run1',
                                    'hypothesisId': 'F',
                                    'location': 'QuestionAPIView.post:integer_min_ge_max',
                                    'message': 'Min >= Max',
                                    'data': {'min_val': min_val, 'max_val': max_val},
                                    'timestamp': int(__import__('time').time() * 1000)
                                }) + '\n')
                        except: pass
                        # #endregion
                        return JsonResponse({'error': '最小值必须小于最大值'}, status=400)
                except (ValueError, TypeError) as e:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'F',
                                'location': 'QuestionAPIView.post:integer_parse_error',
                                'message': 'Error parsing integers',
                                'data': {'error': str(e), 'min': config.get('min'), 'max': config.get('max')},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': f'最小值和最大值必须是有效整数: {str(e)}'}, status=400)
            elif question_type in ['single_choice', 'multi_choice']:
                # 验证选项配置（会议问卷仅需中文选项，英文存库时复制中文）
                if not isinstance(config, dict) or not config.get('options') or len(config['options']) == 0:
                    return JsonResponse({'error': '选择题必须至少提供一个选项'}, status=400)
                new_options = []
                for idx, option in enumerate(config['options']):
                    if isinstance(option, dict):
                        if not option.get('label'):
                            return JsonResponse({'error': f'选项 {idx + 1}：请填写选项文字'}, status=400)
                        opt = dict(option)
                        if is_meeting_q:
                            if not (opt.get('label_en') or '').strip():
                                opt['label_en'] = opt['label']
                        elif not opt.get('label_en'):
                            return JsonResponse({'error': f'选项 {idx + 1}：中英文都必须填写'}, status=400)
                        new_options.append(opt)
                    else:
                        return JsonResponse({'error': f'选项 {idx + 1}：格式无效'}, status=400)
                config = dict(config)
                config['options'] = new_options
            
            # 验证占位符（如果填写了中文，英文也必填）——会议问卷不要求英文占位符
            if not is_meeting_q and data.get('placeholder') and not data.get('placeholder_en'):
                return JsonResponse({'error': '如果填写了占位符提示（中文），则占位符提示（英文）也必填'}, status=400)
            
            # 使用 raw SQL 创建问题，避免查询不存在的字段
            from django.db import connection
            import uuid as uuid_module
            
            question_id = uuid_module.uuid4()
            prompt_en = (data.get('prompt_en') or '').strip()
            placeholder = data.get('placeholder')
            placeholder_en = data.get('placeholder_en')
            if is_meeting_q and placeholder and not placeholder_en:
                placeholder_en = placeholder
            
            with connection.cursor() as cursor:
                # 检查字段是否存在，然后构建 SQL
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'questions' 
                    AND column_name IN ('prompt_en', 'placeholder_en')
                """)
                existing_columns = {row[0] for row in cursor.fetchall()}
                
                if 'prompt_en' in existing_columns and 'placeholder_en' in existing_columns:
                    # 字段存在，使用完整 SQL
                    cursor.execute("""
                        INSERT INTO questions 
                        (id, questionnaire_id, section_id, order_index, prompt, prompt_en, type, 
                         is_required, placeholder, placeholder_en, config, is_active, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, [
                        question_id, data['questionnaire'], data['section'], data['order_index'],
                        data['prompt'], prompt_en, data['question_type'],
                        data.get('is_required', False), placeholder, placeholder_en,
                        json.dumps(config) if config else None,
                        data.get('is_active', True), datetime.now(), datetime.now()
                    ])
                elif 'prompt_en' in existing_columns:
                    # 只有 prompt_en 字段
                    cursor.execute("""
                        INSERT INTO questions 
                        (id, questionnaire_id, section_id, order_index, prompt, prompt_en, type, 
                         is_required, placeholder, config, is_active, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, [
                        question_id, data['questionnaire'], data['section'], data['order_index'],
                        data['prompt'], prompt_en, data['question_type'],
                        data.get('is_required', False), placeholder,
                        json.dumps(config) if config else None,
                        data.get('is_active', True), datetime.now(), datetime.now()
                    ])
                else:
                    # 字段都不存在，不插入英文字段
                    cursor.execute("""
                        INSERT INTO questions 
                        (id, questionnaire_id, section_id, order_index, prompt, type, 
                         is_required, placeholder, config, is_active, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, [
                        question_id, data['questionnaire'], data['section'], data['order_index'],
                        data['prompt'], data['question_type'],
                        data.get('is_required', False), placeholder,
                        json.dumps(config) if config else None,
                        data.get('is_active', True), datetime.now(), datetime.now()
                    ])
            
            question = Questions.objects.get(id=question_id)
            
            return JsonResponse({
                'id': str(question.id),
                'message': '问题创建成功'
            }, status=201)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def put(self, request, question_id):
        """更新问题"""
        try:
            from django.db import connection

            row_q = Questions.objects.select_related('questionnaire').filter(id=question_id).first()
            if not row_q:
                return JsonResponse({'error': '问题不存在'}, status=404)
            is_meeting_q = row_q.questionnaire.name == MEETING_QUESTIONNAIRE_NAME

            resp = ensure_superuser_for_meeting_question_by_id(request, question_id)
            if resp:
                return resp

            data = json.loads(request.body)
            
            # 验证必填字段（会议问卷允许清空或不传英文题干）
            if 'prompt_en' in data and not data.get('prompt_en') and not is_meeting_q:
                return JsonResponse({'error': '问题内容（英文）不能为空'}, status=400)
            
            # 验证配置数据
            question_type = data.get('question_type') or row_q.question_type
            if 'config' in data:
                config = data.get('config') or {}
            else:
                config = row_q.config if isinstance(row_q.config, dict) else {}
            if not isinstance(config, dict):
                config = {}
            if data.get('prompt_image_id') is not None:
                config = dict(config)
                config['prompt_image_id'] = data['prompt_image_id'] or None
            
            if question_type == 'integer':
                # 验证整数配置
                if not isinstance(config, dict) or not config.get('min') or not config.get('max'):
                    return JsonResponse({'error': '整数类型必须提供最小值和最大值'}, status=400)
                try:
                    min_val = int(config['min'])
                    max_val = int(config['max'])
                    if min_val >= max_val:
                        return JsonResponse({'error': '最小值必须小于最大值'}, status=400)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '最小值和最大值必须是有效整数'}, status=400)
            elif question_type in ['single_choice', 'multi_choice']:
                if not isinstance(config, dict) or not config.get('options') or len(config['options']) == 0:
                    return JsonResponse({'error': '选择题必须至少提供一个选项'}, status=400)
                new_options = []
                for idx, option in enumerate(config['options']):
                    if isinstance(option, dict):
                        if not option.get('label'):
                            return JsonResponse({'error': f'选项 {idx + 1}：请填写选项文字'}, status=400)
                        opt = dict(option)
                        if is_meeting_q:
                            if not (opt.get('label_en') or '').strip():
                                opt['label_en'] = opt['label']
                        elif not opt.get('label_en'):
                            return JsonResponse({'error': f'选项 {idx + 1}：中英文都必须填写'}, status=400)
                        new_options.append(opt)
                    else:
                        return JsonResponse({'error': f'选项 {idx + 1}：格式无效'}, status=400)
                config = dict(config)
                config['options'] = new_options
            
            # 验证占位符（会议问卷不要求英文占位符）
            if not is_meeting_q and data.get('placeholder') and not data.get('placeholder_en'):
                return JsonResponse({'error': '如果填写了占位符提示（中文），则占位符提示（英文）也必填'}, status=400)

            if is_meeting_q and data.get('placeholder') and not data.get('placeholder_en'):
                data = dict(data)
                data['placeholder_en'] = data['placeholder']
            
            # 使用 raw SQL 更新，避免查询不存在的字段
            with connection.cursor() as cursor:
                # 检查字段是否存在
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'questions' 
                    AND column_name IN ('prompt_en', 'placeholder_en')
                """)
                existing_columns = {row[0] for row in cursor.fetchall()}
                
                # 构建更新语句
                update_fields = []
                update_values = []
                
                if 'prompt' in data:
                    update_fields.append('prompt = %s')
                    update_values.append(data['prompt'])
                if 'prompt_en' in data and 'prompt_en' in existing_columns:
                    update_fields.append('prompt_en = %s')
                    update_values.append(data['prompt_en'])
                if 'question_type' in data:
                    update_fields.append('type = %s')
                    update_values.append(data['question_type'])
                if 'order_index' in data:
                    update_fields.append('order_index = %s')
                    update_values.append(data['order_index'])
                if 'is_required' in data:
                    update_fields.append('is_required = %s')
                    update_values.append(data['is_required'])
                if 'placeholder' in data:
                    update_fields.append('placeholder = %s')
                    update_values.append(data.get('placeholder'))
                if 'placeholder_en' in data and 'placeholder_en' in existing_columns:
                    update_fields.append('placeholder_en = %s')
                    update_values.append(data.get('placeholder_en'))
                if 'config' in data:
                    update_fields.append('config = %s')
                    update_values.append(json.dumps(config) if config else None)
                if 'is_active' in data:
                    update_fields.append('is_active = %s')
                    update_values.append(data['is_active'])
                
                update_fields.append('updated_at = %s')
                update_values.append(datetime.now())
                
                update_values.append(question_id)
                
                sql = f"UPDATE questions SET {', '.join(update_fields)} WHERE id = %s"
                cursor.execute(sql, update_values)
            
            return JsonResponse({
                'id': str(question_id),
                'message': '问题更新成功'
            })
            
        except Questions.DoesNotExist:
            return JsonResponse({'error': '问题不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def delete(self, request, question_id):
        """删除问题"""
        try:
            from holy_marriage_backend.business.models import ClientAnswers, QuestionOptions
            from django.db import connection
            
            # 使用 raw SQL 检查问题是否存在（避免查询不存在的字段）
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM questions WHERE id = %s", [question_id])
                if not cursor.fetchone():
                    return JsonResponse({'error': '问题不存在'}, status=404)

            resp = ensure_superuser_for_meeting_question_by_id(request, question_id)
            if resp:
                return resp

            # 检查答案记录
            answers_count = ClientAnswers.objects.filter(question_id=question_id).count()
            if answers_count > 0:
                return JsonResponse({
                    'error': f'无法删除：该问题有 {answers_count} 条相关的答案记录，请先删除相关答案'
                }, status=400)
            
            # 检查选项记录（如果有的话）
            options_count = QuestionOptions.objects.filter(question_id=question_id).count()
            if options_count > 0:
                # 级联删除选项
                QuestionOptions.objects.filter(question_id=question_id).delete()
            
            # 使用 raw SQL 删除，避免查询不存在的字段和 DO_NOTHING 外键的限制
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM questions WHERE id = %s", [question_id])
                if cursor.rowcount == 0:
                    return JsonResponse({'error': '问题不存在或已被删除'}, status=404)
            
            return JsonResponse({'message': '问题删除成功'})
            
        except Exception as e:
            # 提供更详细的错误信息
            import traceback
            error_msg = str(e)
            error_traceback = traceback.format_exc()
            
            # 检查是否是外键约束错误
            if 'foreign key' in error_msg.lower() or 'constraint' in error_msg.lower() or 'violates foreign key' in error_msg.lower():
                error_msg = '无法删除：该问题正在被使用中，数据库约束阻止删除。请先删除相关的答案记录。'
            
            # 在 DEBUG 模式下返回更详细的信息
            from django.conf import settings
            if settings.DEBUG:
                error_msg = f'{error_msg}\n详细错误：{error_traceback}'
            
            return JsonResponse({'error': error_msg}, status=500)


class QuestionnaireImageUploadView(LoginRequiredMixin, View):
    """问卷题目/选项图片上传 API，返回图片 id 与 80px 高度展示 URL。复用与用户头像相同的 Collection 与创建方式。"""

    def post(self, request):
        from wagtail.models import Collection
        from holy_marriage_backend.images.models import CustomImage

        image_file = request.FILES.get('file') or request.FILES.get('image')
        if not image_file:
            return JsonResponse({'error': '请选择要上传的图片文件'}, status=400)
        if not image_file.content_type or not image_file.content_type.startswith('image/'):
            return JsonResponse({'error': '仅支持图片格式'}, status=400)
        try:
            # 与 business/api/serializer.py 中 _upload_image 一致：使用 Client Images collection
            collection, _ = Collection.objects.get_or_create(name='Client Images')
            image = CustomImage.objects.create(
                title=f'Questionnaire image {datetime.now().strftime("%Y%m%d%H%M%S")}',
                file=image_file,
                collection=collection,
                alt_text='Questionnaire image',
            )
            try:
                url = image.get_rendition('height-80').url
            except Exception:
                url = image.file.url if image.file else None
            return JsonResponse({
                'id': str(image.id),
                'url': url or '',
            })
        except Exception as e:
            logging.getLogger(__name__).exception('问卷图片上传失败')
            return JsonResponse({'error': str(e)}, status=400)


def custom_serve(request, path):
    """自定义文件服务函数，用于Wagtail页面"""
    from wagtail.views import serve
    return serve(request, path)


class ClientCoordinatorAPIView(LoginRequiredMixin, View):
    """客户负责人管理 API"""
    
    def put(self, request, client_id):
        """设置/更新客户负责人"""
        try:
            import json
            from django.db import connection
            from django.utils import timezone
            
            data = json.loads(request.body)
            coordinator_id = data.get('coordinator_id')
            
            if not coordinator_id:
                return JsonResponse({'error': '负责人ID不能为空'}, status=400)
            
            # 验证客户是否存在
            client = Clients.objects.filter(id=client_id).first()
            if not client:
                return JsonResponse({'error': '客户不存在'}, status=404)
            
            # 验证会员等级（只有中级和高级会员可以有负责人）
            if not client.membership_level or client.membership_level not in [2, 3]:
                return JsonResponse({'error': '只有中级会员和高级会员可以拥有负责人'}, status=400)
            
            # 验证负责人用户是否存在
            from holy_marriage_backend.users.models import User
            coordinator = User.objects.filter(id=coordinator_id, is_active=True).first()
            if not coordinator:
                return JsonResponse({'error': '负责人用户不存在或已停用'}, status=400)
            
            # 获取或创建 ClientProfile
            # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
            profile = ClientProfiles.objects.filter(client=client_id).first()
            
            if not profile:
                return JsonResponse({'error': '客户资料不存在'}, status=404)
            
            # 更新 other_info 中的 coordinator
            other_info = profile.other_info or {}
            other_info['coordinator'] = coordinator_id
            
            now = timezone.now()
            
            # 更新数据库 - 使用事务确保数据一致性
            with connection.cursor() as cursor:
                # 1. 更新 client_profiles.other_info
                cursor.execute("""
                    UPDATE client_profiles 
                    SET other_info = %s
                    WHERE client_id = %s
                """, [json.dumps(other_info), client_id])
                
                # 2. 检查 user_clients 表中是否已存在记录
                cursor.execute("""
                    SELECT id FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [coordinator_id, client_id])
                existing_record = cursor.fetchone()
                
                if existing_record:
                    # 更新现有记录
                    cursor.execute("""
                        UPDATE user_clients 
                        SET assigned_at = %s,
                            updated_at = %s,
                            is_primary = %s
                        WHERE user_id = %s AND client_id = %s
                    """, [now, now, False, coordinator_id, client_id])
                else:
                    # 插入新记录
                    cursor.execute("""
                        INSERT INTO user_clients (user_id, client_id, assigned_at, is_primary, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, [coordinator_id, client_id, now, False, now, now])
            
            return JsonResponse({
                'success': True,
                'message': '负责人设置成功',
                'coordinator': {
                    'id': coordinator.id,
                    'name': coordinator.name or coordinator.email,
                    'email': coordinator.email
                }
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': '无效的JSON数据'}, status=400)
        except Exception as e:
            import traceback
            error_traceback = traceback.format_exc()
            error_msg = f'设置负责人失败: {str(e)}'
            
            from django.conf import settings
            if settings.DEBUG:
                error_msg = f'{error_msg}\n详细错误：{error_traceback}'
            
            return JsonResponse({'error': error_msg}, status=500)
    
    def delete(self, request, client_id):
        """删除客户负责人"""
        try:
            import json
            from django.db import connection
            
            # 验证客户是否存在
            client = Clients.objects.filter(id=client_id).first()
            if not client:
                return JsonResponse({'error': '客户不存在'}, status=404)
            
            # 获取 ClientProfile
            # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
            profile = ClientProfiles.objects.filter(client=client_id).first()
            if not profile:
                return JsonResponse({'error': '客户资料不存在'}, status=404)
            
            # 获取当前的负责人ID（如果有）
            coordinator_id = None
            other_info = profile.other_info or {}
            if 'coordinator' in other_info:
                coordinator_id = other_info.get('coordinator')
                del other_info['coordinator']
            
            # 更新数据库 - 使用事务确保数据一致性
            with connection.cursor() as cursor:
                # 1. 更新 client_profiles.other_info（移除 coordinator）
                cursor.execute("""
                    UPDATE client_profiles 
                    SET other_info = %s
                    WHERE client_id = %s
                """, [json.dumps(other_info), client_id])
                
                # 2. 从 user_clients 表中删除记录
                # 如果知道具体的负责人ID，只删除该记录；否则删除该客户的所有记录
                if coordinator_id:
                    cursor.execute("""
                        DELETE FROM user_clients 
                        WHERE user_id = %s AND client_id = %s
                    """, [coordinator_id, client_id])
                else:
                    # 如果不知道具体的负责人ID，删除该客户的所有记录
                    cursor.execute("""
                        DELETE FROM user_clients 
                        WHERE client_id = %s
                    """, [client_id])
            
            return JsonResponse({
                'success': True,
                'message': '负责人已删除'
            })
            
        except Exception as e:
            import traceback
            error_traceback = traceback.format_exc()
            error_msg = f'删除负责人失败: {str(e)}'
            
            from django.conf import settings
            if settings.DEBUG:
                error_msg = f'{error_msg}\n详细错误：{error_traceback}'
            
            return JsonResponse({'error': error_msg}, status=500)


class ExportClientsExcelView(LoginRequiredMixin, View):
    """导出客户数据为Excel"""
    
    def get(self, request):
        # 获取筛选参数（与HomeView相同的筛选逻辑）
        membership_level = request.GET.get('membership_level')
        country = request.GET.get('country')
        city = request.GET.get('city')
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        
        # 获取所有客户端数据并应用筛选（不使用分页，导出所有符合条件的）
        all_clients = Clients.objects.all()
        
        # 会员等级筛选
        if membership_level:
            try:
                all_clients = all_clients.filter(membership_level=int(membership_level))
            except (ValueError, TypeError):
                pass
        
        # 国家/城市筛选
        if country or city:
            profiles_filter = ClientProfiles.objects.all()
            if country:
                profiles_filter = profiles_filter.filter(country=country)
            if city:
                profiles_filter = profiles_filter.filter(city__icontains=city)
            
            # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
            client_ids = profiles_filter.values_list('client', flat=True)
            all_clients = all_clients.filter(id__in=client_ids)
        
        # 注册日期筛选
        if date_from:
            try:
                date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
                all_clients = all_clients.filter(created_at__date__gte=date_from_obj)
            except (ValueError, TypeError):
                pass
        
        if date_to:
            try:
                date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
                all_clients = all_clients.filter(created_at__date__lte=date_to_obj)
            except (ValueError, TypeError):
                pass
        
        # 排序
        all_clients = all_clients.order_by('-created_at')
        
        # 批量获取所有 profile
        client_ids = [client.id for client in all_clients]
        profiles_dict = {
            profile.pk: profile 
            for profile in ClientProfiles.objects.filter(client__in=client_ids)
        }
        
        # 创建Excel工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "客户列表"
        
        # 定义表头
        headers = ['姓名', '年龄', '性别', '收入', '会员等级', '国家', '城市', '注册日期']
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        
        # 写入表头
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # 会员等级映射
        membership_level_map = {
            1: '普通会员',
            2: '中级会员',
            3: '高级会员',
        }
        
        # 写入数据
        row_num = 2
        for client in all_clients:
            profile = profiles_dict.get(client.id)
            
            # 性别显示
            gender_display = ''
            if profile and profile.gender:
                if profile.gender == 'male' or profile.gender == '男':
                    gender_display = '男'
                elif profile.gender == 'female' or profile.gender == '女':
                    gender_display = '女'
                else:
                    gender_display = profile.gender
            
            # 会员等级显示
            membership_display = ''
            if client.membership_level:
                membership_display = membership_level_map.get(client.membership_level, '')
            
            # 获取客户名称：优先使用 first_name + last_name，否则使用 email
            client_name = None
            if client.first_name or client.last_name:
                client_name = f"{client.first_name or ''} {client.last_name or ''}".strip()
            if not client_name:
                client_name = client.email or '未命名'
            
            # 写入行数据
            ws.cell(row=row_num, column=1, value=client_name)
            ws.cell(row=row_num, column=2, value=profile.age if profile else None)
            ws.cell(row=row_num, column=3, value=gender_display)
            ws.cell(row=row_num, column=4, value=float(profile.income) if profile and profile.income else None)
            ws.cell(row=row_num, column=5, value=membership_display)
            ws.cell(row=row_num, column=6, value=profile.country if profile else None)
            ws.cell(row=row_num, column=7, value=profile.city if profile else None)
            ws.cell(row=row_num, column=8, value=client.created_at.strftime('%Y-%m-%d') if client.created_at else None)
            
            row_num += 1
        
        # 调整列宽
        column_widths = [20, 10, 10, 15, 15, 15, 15, 15]
        for col_num, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col_num)].width = width
        
        # 设置行高
        ws.row_dimensions[1].height = 25
        
        # 创建HTTP响应
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        filename = f"客户列表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # 保存工作簿到响应
        wb.save(response)
        
        return response


class EmailComposeView(LoginRequiredMixin, TemplateView):
    """邮件编辑页面"""
    template_name = "pages/email_compose.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 获取筛选参数（用于预填充客户筛选条件）
        membership_level = self.request.GET.get('membership_level')
        country = self.request.GET.get('country')
        city = self.request.GET.get('city')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        
        # 获取所有国家列表（用于筛选下拉框）
        countries = ClientProfiles.objects.exclude(country__isnull=True).exclude(country='').values_list('country', flat=True).distinct().order_by('country')
        context['countries'] = list(countries)
        
        # 传递当前筛选参数
        context['current_filters'] = {
            'membership_level': membership_level or '',
            'country': country or '',
            'city': city or '',
            'date_from': date_from or '',
            'date_to': date_to or '',
        }
        
        return context


class SendEmailAPIView(LoginRequiredMixin, View):
    """发送邮件API"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            subject = data.get('subject', '').strip()
            content = data.get('content', '').strip()
            is_html = data.get('is_html', True)
            
            # 筛选条件
            membership_level = data.get('membership_level')
            country = data.get('country')
            city = data.get('city')
            date_from = data.get('date_from')
            date_to = data.get('date_to')
            selected_client_ids = data.get('selected_client_ids', [])  # 选中的客户ID列表
            
            if not subject:
                return JsonResponse({'error': '邮件主题不能为空'}, status=400)
            
            if not content:
                return JsonResponse({'error': '邮件内容不能为空'}, status=400)
            
            # 获取收件人列表
            clients_query = Clients.objects.filter(email__isnull=False).exclude(email='')
            
            # 如果指定了选中的客户ID，优先使用
            if selected_client_ids:
                try:
                    client_ids = [uuid.UUID(cid) for cid in selected_client_ids]
                    clients_query = clients_query.filter(id__in=client_ids)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '无效的客户ID格式'}, status=400)
            else:
                # 否则使用筛选条件
                # 会员等级筛选
                if membership_level:
                    try:
                        clients_query = clients_query.filter(membership_level=int(membership_level))
                    except (ValueError, TypeError):
                        pass
                
                # 国家/城市筛选
                if country or city:
                    profiles_filter = ClientProfiles.objects.all()
                    if country:
                        profiles_filter = profiles_filter.filter(country=country)
                    if city:
                        profiles_filter = profiles_filter.filter(city__icontains=city)
                    
                    # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
                    client_ids = profiles_filter.values_list('client', flat=True)
                    clients_query = clients_query.filter(id__in=client_ids)
                
                # 注册日期筛选
                if date_from:
                    try:
                        date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
                        clients_query = clients_query.filter(created_at__date__gte=date_from_obj)
                    except (ValueError, TypeError):
                        pass
                
                if date_to:
                    try:
                        date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
                        clients_query = clients_query.filter(created_at__date__lte=date_to_obj)
                    except (ValueError, TypeError):
                        pass
            
            # 获取所有符合条件的客户邮箱
            clients = clients_query.values_list('email', flat=True).distinct()
            recipient_list = list(clients)
            
            if not recipient_list:
                return JsonResponse({'error': '没有找到符合条件的客户邮箱'}, status=400)
            
            # 发送邮件
            success_count = 0
            failed_count = 0
            failed_emails = []
            
            for recipient_email in recipient_list:
                try:
                    if is_html:
                        # 发送HTML邮件
                        # 从HTML中提取纯文本（简单处理）
                        text_content = re.sub(r'<[^>]+>', '', content).strip()
                        if not text_content:
                            text_content = content
                        
                        msg = EmailMultiAlternatives(
                            subject=subject,
                            body=text_content,  # 纯文本版本（用于不支持HTML的客户端）
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            to=[recipient_email],
                        )
                        msg.attach_alternative(content, "text/html")
                        msg.send()
                    else:
                        # 发送纯文本邮件
                        send_mail(
                            subject=subject,
                            message=content,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[recipient_email],
                            fail_silently=False,
                        )
                    success_count += 1
                except Exception as e:
                    logger = logging.getLogger(__name__)
                    error_msg = str(e)
                    logger.error(f'邮件发送失败 - 收件人: {recipient_email}, 错误: {error_msg}', exc_info=True)
                    failed_count += 1
                    failed_emails.append({
                        'email': recipient_email,
                        'error': error_msg
                    })
            
            # 记录发送结果
            logger = logging.getLogger(__name__)
            logger.info(f'邮件发送完成 - 总数: {len(recipient_list)}, 成功: {success_count}, 失败: {failed_count}')
            
            return JsonResponse({
                'success': True,
                'message': f'邮件发送完成：成功 {success_count} 封，失败 {failed_count} 封',
                'success_count': success_count,
                'failed_count': failed_count,
                'total_count': len(recipient_list),
                'failed_emails': failed_emails[:20]  # 返回前20个失败的邮箱（增加显示数量）
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': '无效的JSON数据'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'发送邮件时发生错误: {str(e)}'}, status=500)


class GetFilteredClientsAPIView(LoginRequiredMixin, View):
    """获取筛选后的客户列表API（用于邮件发送前预览）"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            # 筛选条件
            membership_level = data.get('membership_level')
            country = data.get('country')
            city = data.get('city')
            date_from = data.get('date_from')
            date_to = data.get('date_to')
            selected_client_ids = data.get('selected_client_ids', [])
            
            # 获取客户列表
            clients_query = Clients.objects.filter(email__isnull=False).exclude(email='')
            
            # 如果指定了选中的客户ID，优先使用
            if selected_client_ids:
                try:
                    client_ids = [uuid.UUID(cid) for cid in selected_client_ids]
                    clients_query = clients_query.filter(id__in=client_ids)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '无效的客户ID格式'}, status=400)
            else:
                # 否则使用筛选条件
                if membership_level:
                    try:
                        clients_query = clients_query.filter(membership_level=int(membership_level))
                    except (ValueError, TypeError):
                        pass
                
                if country or city:
                    profiles_filter = ClientProfiles.objects.all()
                    if country:
                        profiles_filter = profiles_filter.filter(country=country)
                    if city:
                        profiles_filter = profiles_filter.filter(city__icontains=city)
                    
                    # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
                    client_ids = profiles_filter.values_list('client', flat=True)
                    clients_query = clients_query.filter(id__in=client_ids)
                
                if date_from:
                    try:
                        date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
                        clients_query = clients_query.filter(created_at__date__gte=date_from_obj)
                    except (ValueError, TypeError):
                        pass
                
                if date_to:
                    try:
                        date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
                        clients_query = clients_query.filter(created_at__date__lte=date_to_obj)
                    except (ValueError, TypeError):
                        pass
            
            # 获取客户信息
            clients = clients_query.values('id', 'first_name', 'last_name', 'email', 'membership_level', 'created_at')
            
            # 批量获取profile信息
            client_ids = [c['id'] for c in clients]
            # ClientProfiles的主键是client（OneToOneField），已明确指定db_column='client_id'
            profiles_dict = {
                profile.pk: profile 
                for profile in ClientProfiles.objects.filter(client__in=client_ids)
            }
            
            clients_list = []
            for client in clients:
                profile = profiles_dict.get(client['id'])
                # 获取客户名称：优先使用 first_name + last_name，否则使用 email
                client_name = None
                if client.get('first_name') or client.get('last_name'):
                    client_name = f"{client.get('first_name') or ''} {client.get('last_name') or ''}".strip()
                if not client_name:
                    client_name = client.get('email') or '未命名'
                
                clients_list.append({
                    'id': str(client['id']),
                    'name': client_name,
                    'email': client['email'],
                    'country': profile.country if profile else None,
                    'city': profile.city if profile else None,
                    'membership_level': client['membership_level'],
                })
            
            return JsonResponse({
                'success': True,
                'count': len(clients_list),
                'clients': clients_list
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': '无效的JSON数据'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'获取客户列表时发生错误: {str(e)}'}, status=500)


class ExpectationQuestionsManagementView(LoginRequiredMixin, TemplateView):
    """期望问卷问题管理页面视图"""
    template_name = "pages/expectation_questions_management.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 获取section ID
        section_id = self.kwargs.get('section_id')
        
        try:
            # 获取section（期望问卷的章节）
            section = QuestionnaireSections.objects.get(id=section_id)
            context['section'] = section
            
            # 获取期望问卷的问题引用列表
            references = ExpectationQuestionReference.objects.filter(
                expectation_section_id=section_id
            ).select_related('referenced_question').order_by('order_index')
            
            # 获取所有引用的配置
            from django.db import connection
            import json as json_module
            reference_ids = [str(ref.id) for ref in references]
            configs_dict = {}
            
            if reference_ids:
                with connection.cursor() as cursor:
                    placeholders = ','.join(['%s'] * len(reference_ids))
                    cursor.execute(f"""
                        SELECT expectation_reference_id, number_min, number_max, custom_options
                        FROM expectation_question_configs 
                        WHERE expectation_reference_id IN ({placeholders})
                    """, reference_ids)
                    for row in cursor.fetchall():
                        custom_options = None
                        if row[3]:
                            try:
                                custom_options = json_module.loads(row[3])
                            except:
                                custom_options = None
                        configs_dict[str(row[0])] = {
                            'number_min': row[1],
                            'number_max': row[2],
                            'custom_options': custom_options
                        }
            
            # 构建问题列表（包含引用的原问题信息）
            questions_list = []
            for ref in references:
                if ref.referenced_question:
                    question = ref.referenced_question
                    # 获取选项数量
                    options_count = 0
                    if question.config and isinstance(question.config, dict):
                        if question.question_type in ['single_choice', 'multi_choice']:
                            options = question.config.get('options', [])
                            options_count = len(options) if isinstance(options, list) else 0
                    
                    # 获取期望条件配置
                    expectation_config = configs_dict.get(str(ref.id), {})
                    
                    questions_list.append({
                        'id': str(ref.id),  # 引用ID
                        'reference_id': str(ref.id),
                        'question_id': str(question.id),  # 原问题ID
                        'order_index': ref.order_index,
                        'prompt': question.prompt,
                        'prompt_en': getattr(question, 'prompt_en', ''),
                        'question_type': question.question_type,
                        'is_required': question.is_required,
                        'placeholder': getattr(question, 'placeholder', None),
                        'placeholder_en': getattr(question, 'placeholder_en', None),
                        'config': question.config,
                        'is_active': question.is_active,
                        'options_count': options_count,
                        'expectation_config': expectation_config,  # 期望条件配置
                        'data_attrs': f'data-reference-id="{ref.id}" data-question-id="{question.id}"',
                    })
            
            context['questions'] = questions_list
            
            # 配置表格列
            context['columns'] = [
                {'label': '#', 'width': '50px'},
                {'label': '问题内容'},
                {'label': '类型', 'width': '120px'},
                {'label': '必填', 'width': '80px'},
                {'label': '选项数', 'width': '100px'},
                {'label': '状态', 'width': '80px'},
                {'label': '操作', 'width': '120px'},
            ]
            
        except QuestionnaireSections.DoesNotExist:
            context['section'] = None
            context['questions'] = []
            context['columns'] = [
                {'label': '#', 'width': '50px'},
                {'label': '问题内容'},
                {'label': '类型', 'width': '120px'},
                {'label': '必填', 'width': '80px'},
                {'label': '选项数', 'width': '100px'},
                {'label': '状态', 'width': '80px'},
                {'label': '操作', 'width': '120px'},
            ]
        
        return context


class ExpectationQuestionAPIView(LoginRequiredMixin, View):
    """期望问卷问题管理 API 视图 - 支持 GET, POST, PUT, DELETE"""
    
    def get(self, request, reference_id=None):
        """获取期望问卷问题引用列表或单个引用"""
        try:
            if reference_id:
                # 获取单个引用
                ref = ExpectationQuestionReference.objects.select_related(
                    'referenced_question'
                ).get(id=reference_id)
                
                question = ref.referenced_question
                if not question:
                    return JsonResponse({'error': '引用的原问题不存在'}, status=404)
                
                # 获取英文字段（使用 raw SQL）
                prompt_en = ''
                placeholder_en = ''
                try:
                    from django.db import connection
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            SELECT prompt_en, placeholder_en 
                            FROM questions 
                            WHERE id = %s
                        """, [question.id])
                        row = cursor.fetchone()
                        if row:
                            prompt_en = row[0] or ''
                            placeholder_en = row[1] or ''
                except Exception:
                    pass
                
                # 获取期望条件配置
                expectation_config = None
                try:
                    from django.db import connection
                    import json as json_module
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            SELECT number_min, number_max, custom_options
                            FROM expectation_question_configs 
                            WHERE expectation_reference_id = %s
                        """, [reference_id])
                        row = cursor.fetchone()
                        if row:
                            custom_options = None
                            if row[2]:
                                try:
                                    custom_options = json_module.loads(row[2])
                                except:
                                    custom_options = None
                            expectation_config = {
                                'number_min': row[0],
                                'number_max': row[1],
                                'custom_options': custom_options
                            }
                except Exception:
                    pass
                
                return JsonResponse({
                    'reference_id': str(ref.id),
                    'question_id': str(question.id),
                    'expectation_section': str(ref.expectation_section_id),
                    'order_index': ref.order_index,
                    'prompt': question.prompt,
                    'prompt_en': prompt_en,
                    'question_type': question.question_type,
                    'is_required': question.is_required,
                    'placeholder': getattr(question, 'placeholder', None),
                    'placeholder_en': placeholder_en,
                    'config': question.config,
                    'is_active': question.is_active,
                    'expectation_config': expectation_config,
                })
            else:
                # 获取引用列表（按section过滤）
                section_id = request.GET.get('section_id')
                if not section_id:
                    return JsonResponse({'error': '缺少section_id参数'}, status=400)
                
                references = ExpectationQuestionReference.objects.filter(
                    expectation_section_id=section_id
                ).select_related('referenced_question').order_by('order_index')
                
                references_data = []
                question_ids = [ref.referenced_question_id for ref in references if ref.referenced_question_id]
                english_data = {}
                
                # 批量获取英文字段
                if question_ids:
                    try:
                        from django.db import connection
                        with connection.cursor() as cursor:
                            placeholders = ','.join(['%s'] * len(question_ids))
                            cursor.execute(f"""
                                SELECT id, prompt_en, placeholder_en 
                                FROM questions 
                                WHERE id IN ({placeholders})
                            """, question_ids)
                            for row in cursor.fetchall():
                                english_data[row[0]] = {
                                    'prompt_en': row[1] or '',
                                    'placeholder_en': row[2] or ''
                                }
                    except Exception:
                        pass
                
                for ref in references:
                    if ref.referenced_question:
                        question = ref.referenced_question
                        q_id = question.id
                        en_data = english_data.get(q_id, {'prompt_en': '', 'placeholder_en': ''})
                        
                        references_data.append({
                            'reference_id': str(ref.id),
                            'question_id': str(question.id),
                            'expectation_section': str(ref.expectation_section_id),
                            'order_index': ref.order_index,
                            'prompt': question.prompt,
                            'prompt_en': en_data['prompt_en'],
                            'question_type': question.question_type,
                            'is_required': question.is_required,
                            'placeholder': getattr(question, 'placeholder', None),
                            'placeholder_en': en_data['placeholder_en'],
                            'config': question.config,
                            'is_active': question.is_active,
                        })
                
                return JsonResponse(references_data, safe=False)
        except ExpectationQuestionReference.DoesNotExist:
            return JsonResponse({'error': '引用不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def post(self, request):
        """创建新的问题引用（选择原问题）"""
        try:
            data = json.loads(request.body)
            
            # 验证必需字段
            required_fields = ['expectation_section', 'referenced_question_id', 'order_index']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({'error': f'缺少必需字段: {field}'}, status=400)
            
            # 验证引用的原问题是否存在
            try:
                referenced_question = Questions.objects.get(id=data['referenced_question_id'])
            except Questions.DoesNotExist:
                return JsonResponse({'error': '引用的原问题不存在'}, status=404)

            if question_belongs_to_meeting_questionnaire(referenced_question):
                return JsonResponse({'error': '不可引用客户会议问卷中的题目'}, status=400)
            
            # 验证section是否存在
            try:
                section = QuestionnaireSections.objects.get(id=data['expectation_section'])
            except QuestionnaireSections.DoesNotExist:
                return JsonResponse({'error': '期望问卷章节不存在'}, status=404)
            
            # 检查order_index是否已存在
            existing_ref = ExpectationQuestionReference.objects.filter(
                expectation_section_id=data['expectation_section'],
                order_index=data['order_index']
            ).first()
            
            if existing_ref:
                return JsonResponse({'error': f'顺序索引 {data["order_index"]} 已被占用'}, status=400)
            
            # 检查是否已经引用了这个问题
            duplicate_ref = ExpectationQuestionReference.objects.filter(
                expectation_section_id=data['expectation_section'],
                referenced_question_id=data['referenced_question_id']
            ).first()
            
            if duplicate_ref:
                return JsonResponse({'error': '该问题已被引用'}, status=400)
            
            # 创建引用
            from django.db import connection
            import uuid as uuid_module
            
            reference_id = uuid_module.uuid4()
            
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO expectation_question_references 
                    (id, expectation_section_id, referenced_question_id, order_index, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, [
                    reference_id,
                    data['expectation_section'],
                    data['referenced_question_id'],
                    data['order_index'],
                    datetime.now(),
                    datetime.now()
                ])
            
            ref = ExpectationQuestionReference.objects.get(id=reference_id)
            
            return JsonResponse({
                'reference_id': str(ref.id),
                'message': '问题引用创建成功'
            }, status=201)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def put(self, request, reference_id):
        """更新问题引用（更换引用的原问题或调整顺序）"""
        try:
            data = json.loads(request.body)
            
            # 获取引用
            try:
                ref = ExpectationQuestionReference.objects.get(id=reference_id)
            except ExpectationQuestionReference.DoesNotExist:
                return JsonResponse({'error': '引用不存在'}, status=404)
            
            # 更新引用的原问题
            if 'referenced_question_id' in data:
                # 验证新的原问题是否存在
                try:
                    new_question = Questions.objects.get(id=data['referenced_question_id'])
                except Questions.DoesNotExist:
                    return JsonResponse({'error': '引用的原问题不存在'}, status=404)

                if question_belongs_to_meeting_questionnaire(new_question):
                    return JsonResponse({'error': '不可引用客户会议问卷中的题目'}, status=400)
                
                # 检查是否已经引用了这个问题（排除当前引用）
                duplicate_ref = ExpectationQuestionReference.objects.filter(
                    expectation_section_id=ref.expectation_section_id,
                    referenced_question_id=data['referenced_question_id']
                ).exclude(id=reference_id).first()
                
                if duplicate_ref:
                    return JsonResponse({'error': '该问题已被引用'}, status=400)
                
                ref.referenced_question_id = data['referenced_question_id']
            
            # 更新顺序
            if 'order_index' in data:
                new_order = data['order_index']
                # 检查新顺序是否被占用（排除当前引用）
                existing_ref = ExpectationQuestionReference.objects.filter(
                    expectation_section_id=ref.expectation_section_id,
                    order_index=new_order
                ).exclude(id=reference_id).first()
                
                if existing_ref:
                    return JsonResponse({'error': f'顺序索引 {new_order} 已被占用'}, status=400)
                
                ref.order_index = new_order
            
            # 保存更新
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE expectation_question_references 
                    SET referenced_question_id = %s, order_index = %s, updated_at = %s
                    WHERE id = %s
                """, [
                    ref.referenced_question_id,
                    ref.order_index,
                    datetime.now(),
                    reference_id
                ])
            
            return JsonResponse({
                'reference_id': str(reference_id),
                'message': '问题引用更新成功'
            })
            
        except ExpectationQuestionReference.DoesNotExist:
            return JsonResponse({'error': '引用不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def delete(self, request, reference_id):
        """删除问题引用"""
        try:
            ref = ExpectationQuestionReference.objects.get(id=reference_id)
            
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM expectation_question_references 
                    WHERE id = %s
                """, [reference_id])
            
            return JsonResponse({'message': '问题引用删除成功'})
            
        except ExpectationQuestionReference.DoesNotExist:
            return JsonResponse({'error': '引用不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class ExpectationQuestionConfigAPIView(LoginRequiredMixin, View):
    """期望问卷问题配置 API 视图 - 管理期望条件的配置（数字范围或自定义选项）"""
    
    def post(self, request, reference_id):
        """创建或更新期望条件配置"""
        try:
            data = json.loads(request.body)
            
            # 验证引用是否存在
            try:
                ref = ExpectationQuestionReference.objects.get(id=reference_id)
            except ExpectationQuestionReference.DoesNotExist:
                return JsonResponse({'error': '期望条件引用不存在'}, status=404)
            
            # 获取问题类型
            question = ref.referenced_question
            question_type = question.question_type
            
            # 验证和准备配置数据
            number_min = data.get('number_min')
            number_max = data.get('number_max')
            custom_options = data.get('custom_options')
            
            # 验证数字类型配置
            if question_type == 'integer':
                if number_min is None or number_max is None:
                    return JsonResponse({'error': '整数类型必须提供最小值和最大值'}, status=400)
                try:
                    number_min = int(number_min)
                    number_max = int(number_max)
                    if number_min >= number_max:
                        return JsonResponse({'error': '最小值必须小于最大值'}, status=400)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '最小值和最大值必须是有效整数'}, status=400)
            else:
                # 非整数类型不应该有数字配置
                number_min = None
                number_max = None
            
            # 验证选择题自定义选项
            if question_type in ['single_choice', 'multi_choice']:
                if custom_options:
                    if not isinstance(custom_options, list):
                        return JsonResponse({'error': '自定义选项必须是数组'}, status=400)
                    for idx, option in enumerate(custom_options):
                        if not isinstance(option, dict):
                            return JsonResponse({'error': f'自定义选项 {idx + 1} 必须是对象'}, status=400)
                        if not option.get('label') or not option.get('label_en'):
                            return JsonResponse({'error': f'自定义选项 {idx + 1}：中英文都必须填写'}, status=400)
            else:
                # 非选择题不应该有自定义选项
                custom_options = None
            
            # 使用 raw SQL 创建或更新配置
            from django.db import connection
            import uuid as uuid_module
            import json as json_module
            
            with connection.cursor() as cursor:
                # 检查配置是否已存在
                cursor.execute("""
                    SELECT id FROM expectation_question_configs 
                    WHERE expectation_reference_id = %s
                """, [reference_id])
                existing = cursor.fetchone()
                
                if existing:
                    # 更新现有配置
                    cursor.execute("""
                        UPDATE expectation_question_configs 
                        SET number_min = %s, number_max = %s, custom_options = %s, updated_at = %s
                        WHERE expectation_reference_id = %s
                    """, [
                        number_min,
                        number_max,
                        json_module.dumps(custom_options) if custom_options else None,
                        datetime.now(),
                        reference_id
                    ])
                    config_id = existing[0]
                else:
                    # 创建新配置
                    config_id = uuid_module.uuid4()
                    cursor.execute("""
                        INSERT INTO expectation_question_configs 
                        (id, expectation_reference_id, number_min, number_max, custom_options, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, [
                        config_id,
                        reference_id,
                        number_min,
                        number_max,
                        json_module.dumps(custom_options) if custom_options else None,
                        datetime.now(),
                        datetime.now()
                    ])
            
            return JsonResponse({
                'config_id': str(config_id),
                'message': '期望条件配置保存成功'
            }, status=201 if not existing else 200)
            
        except ExpectationQuestionReference.DoesNotExist:
            return JsonResponse({'error': '期望条件引用不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def get(self, request, reference_id):
        """获取期望条件配置"""
        try:
            from django.db import connection
            import json as json_module
            
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT id, number_min, number_max, custom_options, created_at, updated_at
                    FROM expectation_question_configs 
                    WHERE expectation_reference_id = %s
                """, [reference_id])
                row = cursor.fetchone()
                
                if not row:
                    return JsonResponse({'error': '配置不存在'}, status=404)
                
                custom_options = None
                if row[3]:
                    try:
                        custom_options = json_module.loads(row[3])
                    except:
                        custom_options = None
                
                return JsonResponse({
                    'config_id': str(row[0]),
                    'number_min': row[1],
                    'number_max': row[2],
                    'custom_options': custom_options,
                    'created_at': row[4].isoformat() if row[4] else None,
                    'updated_at': row[5].isoformat() if row[5] else None,
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class QuestionOptionsAPIView(LoginRequiredMixin, View):
    """获取问题的选项列表 API"""
    
    def get(self, request, question_id):
        """获取指定问题的所有选项"""
        # #region agent log
        import json as json_module
        import logging
        logger = logging.getLogger(__name__)
        try:
            with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                f.write(json_module.dumps({
                    'sessionId': 'debug-session',
                    'runId': 'run1',
                    'hypothesisId': 'A',
                    'location': 'QuestionOptionsAPIView.get:entry',
                    'message': 'API called to get question options',
                    'data': {'question_id': str(question_id)},
                    'timestamp': int(__import__('time').time() * 1000)
                }) + '\n')
        except: pass
        # #endregion
        
        try:
            from holy_marriage_backend.business.models import QuestionOptions, Questions
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'QuestionOptionsAPIView.get:before_query',
                        'message': 'About to query QuestionOptions',
                        'data': {'question_id': str(question_id)},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            # 获取问题的所有选项（从question_options表）
            options = QuestionOptions.objects.filter(
                question_id=question_id,
                is_active=True
            ).order_by('order_index')
            
            # #region agent log
            try:
                options_count = options.count()
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'QuestionOptionsAPIView.get:after_query',
                        'message': 'Query result from question_options table',
                        'data': {'question_id': str(question_id), 'options_count': options_count},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            options_data = []
            for option in options:
                options_data.append({
                    'id': str(option.id),
                    'label': option.label,
                    'label_en': option.label_en or '',
                    'value': option.value,
                    'order_index': option.order_index
                })
            
            # 如果question_options表中没有选项，尝试从问题的config中获取
            if len(options_data) == 0:
                # #region agent log
                try:
                    with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                        f.write(json_module.dumps({
                            'sessionId': 'debug-session',
                            'runId': 'run1',
                            'hypothesisId': 'B',
                            'location': 'QuestionOptionsAPIView.get:fallback_to_config',
                            'message': 'No options in question_options table, trying config',
                            'data': {'question_id': str(question_id)},
                            'timestamp': int(__import__('time').time() * 1000)
                        }) + '\n')
                except: pass
                # #endregion
                
                try:
                    question = Questions.objects.get(id=question_id)
                    if question.config and isinstance(question.config, dict):
                        config_options = question.config.get('options', [])
                        # #region agent log
                        try:
                            with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                                f.write(json_module.dumps({
                                    'sessionId': 'debug-session',
                                    'runId': 'run1',
                                    'hypothesisId': 'B',
                                    'location': 'QuestionOptionsAPIView.get:config_options_found',
                                    'message': 'Found options in question config',
                                    'data': {'question_id': str(question_id), 'config_options_count': len(config_options) if isinstance(config_options, list) else 0},
                                    'timestamp': int(__import__('time').time() * 1000)
                                }) + '\n')
                        except: pass
                        # #endregion
                        
                        if isinstance(config_options, list) and len(config_options) > 0:
                            # 从config中提取选项（生成临时ID）
                            import uuid as uuid_module
                            for idx, opt in enumerate(config_options):
                                if isinstance(opt, dict):
                                    # 使用索引生成临时ID（因为config中没有真实ID）
                                    temp_id = f"config_option_{idx}_{uuid_module.uuid4().hex[:8]}"
                                    options_data.append({
                                        'id': temp_id,
                                        'label': opt.get('label', ''),
                                        'label_en': opt.get('label_en', ''),
                                        'value': opt.get('value', ''),
                                        'order_index': idx
                                    })
                except Questions.DoesNotExist:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'C',
                                'location': 'QuestionOptionsAPIView.get:question_not_found',
                                'message': 'Question does not exist',
                                'data': {'question_id': str(question_id)},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
                    return JsonResponse({'error': '问题不存在'}, status=404)
                except Exception as e:
                    # #region agent log
                    try:
                        with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                            f.write(json_module.dumps({
                                'sessionId': 'debug-session',
                                'runId': 'run1',
                                'hypothesisId': 'B',
                                'location': 'QuestionOptionsAPIView.get:config_error',
                                'message': 'Error reading config',
                                'data': {'question_id': str(question_id), 'error': str(e)},
                                'timestamp': int(__import__('time').time() * 1000)
                            }) + '\n')
                    except: pass
                    # #endregion
            
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'A',
                        'location': 'QuestionOptionsAPIView.get:return',
                        'message': 'Returning options data',
                        'data': {'question_id': str(question_id), 'options_count': len(options_data)},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            
            return JsonResponse({
                'success': True,
                'options': options_data
            })
            
        except Exception as e:
            # #region agent log
            try:
                with open(r'c:\MuyangLiMaterials\MuyangLiMaterials\holybird\holy_marriage_backend\holy_marriage_backend\.cursor\debug.log', 'a', encoding='utf-8') as f:
                    f.write(json_module.dumps({
                        'sessionId': 'debug-session',
                        'runId': 'run1',
                        'hypothesisId': 'E',
                        'location': 'QuestionOptionsAPIView.get:exception',
                        'message': 'Exception occurred',
                        'data': {'question_id': str(question_id), 'error': str(e)},
                        'timestamp': int(__import__('time').time() * 1000)
                    }) + '\n')
            except: pass
            # #endregion
            return JsonResponse({'error': str(e)}, status=500)


class AvailableQuestionsAPIView(LoginRequiredMixin, View):
    """获取可用于期望问卷的问题列表（所有注册问卷的问题）"""
    
    def get(self, request):
        """获取所有注册问卷中的问题，按问卷和章节分组"""
        try:
            # 获取所有注册问卷（排除期望问卷）
            registration_questionnaires = Questionnaires.objects.filter(
                is_active=True
            ).exclude(name='expectation_questionnaire').exclude(name=MEETING_QUESTIONNAIRE_NAME)
            
            # 获取期望问卷的section ID（用于排除已引用的问题）
            expectation_section_id = request.GET.get('expectation_section_id')
            referenced_question_ids = set()
            
            if expectation_section_id:
                references = ExpectationQuestionReference.objects.filter(
                    expectation_section_id=expectation_section_id
                ).values_list('referenced_question_id', flat=True)
                # 转换为字符串集合以便比较
                referenced_question_ids = {str(q_id) for q_id in references}
            
            # 构建问题列表，按问卷和章节分组
            questions_by_questionnaire = []
            
            for questionnaire in registration_questionnaires:
                # 获取问卷的章节
                sections = QuestionnaireSections.objects.filter(
                    questionnaire_id=questionnaire.id,
                    is_active=True
                ).order_by('order_index')
                
                questionnaire_data = {
                    'questionnaire_id': str(questionnaire.id),
                    'questionnaire_name': questionnaire.cn_name or questionnaire.name,
                    'sections': []
                }
                
                for section in sections:
                    # 获取章节下的所有问题
                    questions = Questions.objects.filter(
                        section_id=section.id,
                        is_active=True
                    ).order_by('order_index')
                    
                    section_questions = []
                    question_ids_list = [q.id for q in questions]
                    english_data_dict = {}
                    
                    # 批量获取英文字段
                    if question_ids_list:
                        try:
                            from django.db import connection
                            with connection.cursor() as cursor:
                                placeholders = ','.join(['%s'] * len(question_ids_list))
                                cursor.execute(f"""
                                    SELECT id, prompt_en, placeholder_en 
                                    FROM questions 
                                    WHERE id IN ({placeholders})
                                """, question_ids_list)
                                for row in cursor.fetchall():
                                    english_data_dict[row[0]] = {
                                        'prompt_en': row[1] or '',
                                        'placeholder_en': row[2] or ''
                                    }
                        except Exception:
                            pass
                    
                    for question in questions:
                        # 如果提供了expectation_section_id，标记是否已引用
                        is_referenced = str(question.id) in referenced_question_ids if expectation_section_id else False
                        
                        q_id = question.id
                        en_data = english_data_dict.get(q_id, {'prompt_en': '', 'placeholder_en': ''})
                        
                        section_questions.append({
                            'id': str(question.id),
                            'order_index': question.order_index,
                            'prompt': question.prompt,
                            'prompt_en': en_data['prompt_en'],
                            'question_type': question.question_type,
                            'is_required': question.is_required,
                            'placeholder': getattr(question, 'placeholder', None),
                            'placeholder_en': en_data['placeholder_en'],
                            'config': question.config,
                            'is_referenced': is_referenced,
                        })
                    
                    if section_questions:
                        questionnaire_data['sections'].append({
                            'section_id': str(section.id),
                            'section_name': section.cn_name or section.name,
                            'section_key': section.key,
                            'questions': section_questions
                        })
                
                if questionnaire_data['sections']:
                    questions_by_questionnaire.append(questionnaire_data)
            
            return JsonResponse({
                'success': True,
                'questionnaires': questions_by_questionnaire
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class TicketVerifyView(TemplateView):
    """门票核验页（扫码打开，仅展示是否有效及活动信息，不含客户隐私）"""

    template_name = "pages/ticket_verify.html"

    def get_context_data(self, **kwargs):
        from holy_marriage_backend.business.models import ClientActivityPurchase

        context = super().get_context_data(**kwargs)
        token = self.kwargs.get("ticket_token") or ""
        purchase = (
            ClientActivityPurchase.objects.filter(
                ticket_token=token,
                status=ClientActivityPurchase.Status.PAID,
            )
            .only("activity_id", "paid_at")
            .first()
        )
        context["valid"] = purchase is not None
        context["activity_id"] = purchase.activity_id if purchase else None
        context["paid_at"] = purchase.paid_at if purchase else None
        context["activity_title"] = None
        if purchase:
            try:
                ap = ActivityPage.objects.live().public().get(
                    activity_id=purchase.activity_id
                )
                context["activity_title"] = ap.title
            except ActivityPage.DoesNotExist:
                context["activity_title"] = purchase.activity_id
        return context

