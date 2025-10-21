from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView
from django.shortcuts import get_object_or_404, render
from django.http import Http404
from .models import HomePage, ActivityPage, StaticPage, ContentModule
from .serializers import (
    HomePageSerializer, ActivityPageSerializer, 
    StaticPageSerializer, ContentModuleSerializer
)


class HomeView(LoginRequiredMixin, TemplateView):
    """需要登录的首页视图"""
    template_name = "pages/home.html"


class HomePageViewSet(viewsets.ReadOnlyModelViewSet):
    """首页API - 只读"""
    queryset = HomePage.objects.live().public()
    serializer_class = HomePageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'hero_title', 'hero_subtitle']
    ordering_fields = ['first_published_at', 'last_published_at']
    ordering = ['-first_published_at']


class ActivityPageViewSet(viewsets.ReadOnlyModelViewSet):
    """活动页面API - 只读"""
    queryset = ActivityPage.objects.live().public()
    serializer_class = ActivityPageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activity_type']
    search_fields = ['title', 'summary', 'location']
    ordering_fields = ['start_date', 'first_published_at']
    ordering = ['-start_date']


class StaticPageViewSet(viewsets.ReadOnlyModelViewSet):
    """静态页面API - 只读"""
    queryset = StaticPage.objects.live().public()
    serializer_class = StaticPageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['first_published_at', 'last_published_at']
    ordering = ['-first_published_at']


class ContentModuleViewSet(viewsets.ReadOnlyModelViewSet):
    """内容模块API - 只读"""
    queryset = ContentModule.objects.filter(is_active=True)
    serializer_class = ContentModuleSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


class ActivityPageDetailView(DetailView):
    """活动页面详情视图 - 通过 activity_id 访问"""
    model = ActivityPage
    template_name = "pages/activity_page.html"
    context_object_name = "page"
    
    def get_object(self, queryset=None):
        """通过 activity_id 获取活动页面"""
        activity_id = self.kwargs.get('activity_id')
        if queryset is None:
            queryset = ActivityPage.objects.live().public()
        return get_object_or_404(queryset, activity_id=activity_id)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['language'] = self.kwargs.get('language', 'zh')
        return context


class StaticPageDetailView(DetailView):
    """静态页面详情视图 - 通过 slug 访问"""
    model = StaticPage
    template_name = "pages/static_page.html"
    context_object_name = "page"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    
    def get_queryset(self):
        return StaticPage.objects.live().public()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['language'] = self.kwargs.get('language', 'zh')
        return context


def custom_serve(request, path):
    """自定义的Wagtail serve视图，处理我们的URL模式"""
    # 移除末尾的斜杠
    path = path.rstrip('/')
    
    # 尝试匹配活动页面
    try:
        # 检查是否是活动页面的activity_id
        if path.startswith('ACT_'):
            page = ActivityPage.objects.live().public().get(activity_id=path)
            context = {
                'page': page,
                'language': 'zh'
            }
            return render(request, 'pages/activity_page.html', context)
    except ActivityPage.DoesNotExist:
        pass
    
    # 尝试匹配静态页面
    try:
        page = StaticPage.objects.live().public().get(slug=path)
        context = {
            'page': page,
            'language': 'zh'
        }
        return render(request, 'pages/static_page.html', context)
    except StaticPage.DoesNotExist:
        pass
    
    # 如果都不匹配，返回404
    raise Http404("Page not found")

