from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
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
    serializer_class = ContentModuleSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return ContentModule.objects.filter(is_active=True)


def custom_serve(request, path):
    """自定义文件服务函数，用于Wagtail页面"""
    from wagtail.views import serve
    return serve(request, path)

