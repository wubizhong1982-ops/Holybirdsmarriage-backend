from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView
from django.views import View
from django.http import Http404, JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import json
import uuid
from datetime import datetime
from .models import HomePage, ActivityPage, StaticPage, ContentModule, ActivitiesPage
from .serializers import (
    HomePageSerializer, ActivityPageSerializer, 
    StaticPageSerializer, ContentModuleSerializer
)

# 导入问卷相关模型
from holy_marriage_backend.business.models import (
    Questionnaires, QuestionnaireSections, Questions, Clients
)
from holy_marriage_backend.business.models.models import ClientProfiles


class HomeView(LoginRequiredMixin, TemplateView):
    """需要登录的首页视图"""
    template_name = "pages/home.html"
    
    def get_context_data(self, **kwargs):
        """获取问卷数据和客户端数据"""
        context = super().get_context_data(**kwargs)
        
        # 获取活跃的问卷（可以根据需要调整查询）
        questionnaires = Questionnaires.objects.filter(is_active=True).order_by('-updated_at')[:1]
        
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
        
        # 获取筛选参数
        membership_level = self.request.GET.get('membership_level')
        country = self.request.GET.get('country')
        city = self.request.GET.get('city')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        
        # 获取客户端数据（带Profile信息）并分页
        try:
            # 获取所有客户端数据并应用筛选
            all_clients = Clients.objects.all()
            
            # 会员等级筛选
            if membership_level:
                try:
                    all_clients = all_clients.filter(membership_level=int(membership_level))
                except (ValueError, TypeError):
                    pass  # 如果转换失败，忽略该筛选条件
            
            # 国家/城市筛选需要通过 ClientProfiles
            if country or city:
                # 获取符合条件的 profile 的 client_id
                profiles_filter = ClientProfiles.objects.all()
                if country:
                    profiles_filter = profiles_filter.filter(country=country)
                if city:
                    profiles_filter = profiles_filter.filter(city__icontains=city)
                
                client_ids = profiles_filter.values_list('client_id', flat=True)
                all_clients = all_clients.filter(id__in=client_ids)
            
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
            
            # 创建分页器，每页10条
            paginator = Paginator(all_clients, 10)
            page = self.request.GET.get('page', 1)
            
            try:
                clients_page = paginator.page(page)
            except PageNotAnInteger:
                clients_page = paginator.page(1)
            except EmptyPage:
                clients_page = paginator.page(paginator.num_pages)
            
            # 批量获取当前页的 profile
            client_ids = [client.id for client in clients_page]
            profiles_dict = {
                profile.client_id: profile 
                for profile in ClientProfiles.objects.filter(client_id__in=client_ids)
            }
            
            clients_list = []
            for client in clients_page:
                profile = profiles_dict.get(client.id)
                
                clients_list.append({
                    'id': str(client.id),
                    'name': client.username or client.email or '未命名',
                    'age': profile.age if profile else None,
                    'gender': profile.gender if profile else None,
                    'income': float(profile.income) if profile and profile.income else None,
                    'country': profile.country if profile else None,
                    'city': profile.city if profile else None,
                    'membership_level': client.membership_level if hasattr(client, 'membership_level') else None,
                    'created_at': client.created_at,
                })
            
            context['clients'] = clients_list
            context['clients_page'] = clients_page  # 分页对象
            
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
            
            # 构建筛选查询字符串（用于分页器保留筛选参数）
            filter_params = []
            for key, value in self.request.GET.items():
                if key != 'page' and value:
                    filter_params.append(f"{key}={value}")
            context['filter_query_string'] = '&'.join(filter_params)
            
        except Exception as e:
            # 如果出错，至少提供空列表
            context['clients'] = []
            context['clients_page'] = None
            context['countries'] = []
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
        ]
        
        # 统计数据
        try:
            total_clients = Clients.objects.count()
        except Exception:
            total_clients = 0
        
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
                'title': '待处理',
                'value': '--',
                'icon': 'fa-bell',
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
    search_fields = ['title', 'summary', 'location']
    ordering_fields = ['start_date', 'first_published_at']
    ordering = ['-start_date']
    
    def get_queryset(self):
        return ActivityPage.objects.live().public()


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
        """添加语言上下文"""
        context = super().get_context_data(**kwargs)
        context['language'] = self.kwargs.get('language', 'zh')  # 默认为中文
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
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 获取section ID
        section_id = self.kwargs.get('section_id')
        
        try:
            # 获取section
            section = QuestionnaireSections.objects.get(id=section_id)
            context['section'] = section
            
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
                
                return JsonResponse({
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
                })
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
                
                for question in questions:
                    q_id = question['id']
                    en_data = english_data.get(q_id, {'prompt_en': '', 'placeholder_en': ''})
                    
                    questions_data.append({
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
                    })
                
                return JsonResponse(questions_data, safe=False)
        except Questions.DoesNotExist:
            return JsonResponse({'error': '问题不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def post(self, request):
        """创建新问题"""
        try:
            data = json.loads(request.body)
            
            # 验证必需字段
            required_fields = ['questionnaire', 'section', 'prompt', 'prompt_en', 'question_type', 'order_index']
            for field in required_fields:
                if field not in data or not data.get(field):
                    return JsonResponse({'error': f'缺少必需字段: {field}'}, status=400)
            
            # 验证配置数据
            question_type = data.get('question_type')
            config = data.get('config', {})
            
            if question_type == 'range':
                # 验证范围配置
                if not isinstance(config, dict) or not config.get('min') or not config.get('max'):
                    return JsonResponse({'error': '范围类型必须提供最小值和最大值'}, status=400)
                try:
                    min_val = float(config['min'])
                    max_val = float(config['max'])
                    if min_val >= max_val:
                        return JsonResponse({'error': '最小值必须小于最大值'}, status=400)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '最小值和最大值必须是有效数字'}, status=400)
            elif question_type in ['single_choice', 'multi_choice']:
                # 验证选项配置
                if not isinstance(config, dict) or not config.get('options') or len(config['options']) == 0:
                    return JsonResponse({'error': '选择题必须至少提供一个选项'}, status=400)
                # 验证每个选项都有中英文
                for idx, option in enumerate(config['options']):
                    if isinstance(option, dict):
                        if not option.get('label') or not option.get('label_en'):
                            return JsonResponse({'error': f'选项 {idx + 1}：中英文都必须填写'}, status=400)
                    else:
                        return JsonResponse({'error': f'选项 {idx + 1}：必须包含中英文'}, status=400)
            
            # 验证占位符（如果填写了中文，英文也必填）
            if data.get('placeholder') and not data.get('placeholder_en'):
                return JsonResponse({'error': '如果填写了占位符提示（中文），则占位符提示（英文）也必填'}, status=400)
            
            # 使用 raw SQL 创建问题，避免查询不存在的字段
            from django.db import connection
            import uuid as uuid_module
            
            question_id = uuid_module.uuid4()
            prompt_en = data.get('prompt_en', '')
            placeholder = data.get('placeholder')
            placeholder_en = data.get('placeholder_en')
            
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
            # 使用 raw SQL 检查问题是否存在，避免查询不存在的字段
            from django.db import connection
            
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM questions WHERE id = %s", [question_id])
                if not cursor.fetchone():
                    return JsonResponse({'error': '问题不存在'}, status=404)
            
            data = json.loads(request.body)
            
            # 验证必填字段
            if 'prompt_en' in data and not data.get('prompt_en'):
                return JsonResponse({'error': '问题内容（英文）不能为空'}, status=400)
            
            # 验证配置数据
            question_type = data.get('question_type')
            config = data.get('config', {})
            
            if question_type == 'range':
                if not isinstance(config, dict) or not config.get('min') or not config.get('max'):
                    return JsonResponse({'error': '范围类型必须提供最小值和最大值'}, status=400)
                try:
                    min_val = float(config['min'])
                    max_val = float(config['max'])
                    if min_val >= max_val:
                        return JsonResponse({'error': '最小值必须小于最大值'}, status=400)
                except (ValueError, TypeError):
                    return JsonResponse({'error': '最小值和最大值必须是有效数字'}, status=400)
            elif question_type in ['single_choice', 'multi_choice']:
                if not isinstance(config, dict) or not config.get('options') or len(config['options']) == 0:
                    return JsonResponse({'error': '选择题必须至少提供一个选项'}, status=400)
                # 验证每个选项都有中英文
                for idx, option in enumerate(config['options']):
                    if isinstance(option, dict):
                        if not option.get('label') or not option.get('label_en'):
                            return JsonResponse({'error': f'选项 {idx + 1}：中英文都必须填写'}, status=400)
                    else:
                        return JsonResponse({'error': f'选项 {idx + 1}：必须包含中英文'}, status=400)
            
            # 验证占位符（如果填写了中文，英文也必填）
            if data.get('placeholder') and not data.get('placeholder_en'):
                return JsonResponse({'error': '如果填写了占位符提示（中文），则占位符提示（英文）也必填'}, status=400)
            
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


def custom_serve(request, path):
    """自定义文件服务函数，用于Wagtail页面"""
    from wagtail.views import serve
    return serve(request, path)

