from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HomeView, HomePageViewSet, ActivityPageViewSet, StaticPageViewSet, ContentModuleViewSet, ActivityPageDetailView, StaticPageDetailView, QuestionsManagementView, ExportClientsExcelView, ClientCoordinatorAPIView
from holy_marriage_backend.business.views import ClientNotesView

router = DefaultRouter()
router.register(r'homepage', HomePageViewSet)
router.register(r'activities', ActivityPageViewSet)  # 活动API路由
router.register(r'static-pages', StaticPageViewSet)
router.register(r'content-modules', ContentModuleViewSet)

app_name = 'pages'

urlpatterns = [
    path('', include(router.urls)),
    path('home/', HomeView.as_view(), name='home'),
    # 导出客户Excel
    path('export-clients-excel/', ExportClientsExcelView.as_view(), name='export_clients_excel'),
    # 客户负责人管理API
    path('api/clients/<uuid:client_id>/coordinator/', ClientCoordinatorAPIView.as_view(), name='client_coordinator'),
    # 问题管理页面
    path('sections/<uuid:section_id>/questions/', QuestionsManagementView.as_view(), name='manage_questions'),
    # 客户笔记页面
    path('clients/<uuid:client_id>/notes/', ClientNotesView.as_view(), name='client_notes'),
    # 注意：移除了activity/路径，让Wagtail处理ActivityPage的路由
    # ActivityPage作为ActivitiesPage的子页面，URL应该是 /activities/ACT_20251024024542_c00c75d1/
    # 注意：移除了activities/路径，让Wagtail处理ActivitiesPage的路由
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
]
