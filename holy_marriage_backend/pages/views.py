from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView
from django.http import Http404
from .models import HomePage, ActivityPage, StaticPage, ContentModule, ActivitiesPage
from .serializers import (
    HomePageSerializer, ActivityPageSerializer, 
    StaticPageSerializer, ContentModuleSerializer
)

# 导入问卷相关模型
from holy_marriage_backend.business.models import (
    Questionnaires, QuestionnaireSections
)


class HomeView(LoginRequiredMixin, TemplateView):
    """需要登录的首页视图"""
    template_name = "pages/home.html"
    
    def get_context_data(self, **kwargs):
        """获取问卷数据"""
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


def custom_serve(request, path):
    """自定义文件服务函数，用于Wagtail页面"""
    from wagtail.views import serve
    return serve(request, path)

