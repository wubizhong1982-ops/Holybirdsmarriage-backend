from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.renderers import JSONRenderer
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import ActivityPageSerializer
from holy_marriage_backend.pages.models import ActivityPage


class ActivityPageViewSet(viewsets.ReadOnlyModelViewSet):
    """活动页面API - 只读"""
    queryset = ActivityPage.objects.live().public()
    serializer_class = ActivityPageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    renderer_classes = [JSONRenderer]  # 只使用JSON渲染器，禁用HTML渲染
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activity_type']
    search_fields = ['title', 'summary', 'location']
    ordering_fields = ['start_date', 'first_published_at']
    ordering = ['-start_date']

