from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HomeView, HomePageViewSet, ActivityPageViewSet, StaticPageViewSet, ContentModuleViewSet, ActivityPageDetailView, StaticPageDetailView, QuestionsManagementView, ExpectationQuestionsManagementView, ExportClientsExcelView, ClientCoordinatorAPIView, EmailComposeView, SendEmailAPIView, GetFilteredClientsAPIView, ExpectationQuestionAPIView, AvailableQuestionsAPIView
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
    # 期望问卷问题管理页面
    path('sections/<uuid:section_id>/expectation-questions/', ExpectationQuestionsManagementView.as_view(), name='manage_expectation_questions'),
    # 期望问卷问题管理 API
    path('api/business/expectation-questions/', ExpectationQuestionAPIView.as_view(), name='expectation_question_api'),
    path('api/business/expectation-questions/<uuid:reference_id>/', ExpectationQuestionAPIView.as_view(), name='expectation_question_api_detail'),
    # 获取可用问题列表 API（用于选择问题）
    path('api/business/available-questions/', AvailableQuestionsAPIView.as_view(), name='available_questions_api'),
    # 客户笔记页面
    path('clients/<uuid:client_id>/notes/', ClientNotesView.as_view(), name='client_notes'),
    # 邮件编辑页面
    path('email/compose/', EmailComposeView.as_view(), name='email_compose'),
    # 邮件发送API
    path('api/email/send/', SendEmailAPIView.as_view(), name='send_email_api'),
    # 获取筛选后的客户列表API
    path('api/email/clients/', GetFilteredClientsAPIView.as_view(), name='get_filtered_clients_api'),
    # 注意：移除了activity/路径，让Wagtail处理ActivityPage的路由
    # ActivityPage作为ActivitiesPage的子页面，URL应该是 /activities/ACT_20251024024542_c00c75d1/
    # 注意：移除了activities/路径，让Wagtail处理ActivitiesPage的路由
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
]
