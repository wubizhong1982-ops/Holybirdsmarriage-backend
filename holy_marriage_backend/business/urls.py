from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ActivityPageViewSet, ClientNotesAPIView
# 问题管理视图从 pages 应用导入
from holy_marriage_backend.pages.views import (
    QuestionAPIView,
    QuestionnaireImageUploadView,
    ExportClientsExcelView,
    ClientCoordinatorAPIView,
    ExpectationQuestionAPIView,
    ExpectationQuestionConfigAPIView,
    QuestionOptionsAPIView,
    AvailableQuestionsAPIView,
    SendEmailAPIView,
    GetFilteredClientsAPIView,
)
# 客户端API视图
from .api.views import (
    client_register,
    client_login,
    client_profile,
    client_logout,
    client_verify,
    client_resend_verification,
    client_list,
    client_questionnaire_sections,
    client_questions_by_section,
    client_my_answers,
    client_submit_answers,
    client_expectation_criteria,
    client_expectation_criteria_weights,
    postal_lookup,
    countries_list,
    checkout_membership,
    confirm_membership,
    stripe_webhook,
)

router = DefaultRouter()
router.register(r'activities', ActivityPageViewSet)

app_name = 'business'
urlpatterns = [
    path('', include(router.urls)),
    # 客户端期望条件（择偶标准）权重 API，放前以免被其他路由或 Wagtail 兜底
    path('clients/expectation-criteria/', client_expectation_criteria, name='client_expectation_criteria'),
    path('clients/expectation-criteria/weights/', client_expectation_criteria_weights, name='client_expectation_criteria_weights'),
    # 问题管理 API - 使用手动路由，不使用 ViewSet
    path('questions/', QuestionAPIView.as_view(), name='questions_api'),
    path('questions/<uuid:question_id>/', QuestionAPIView.as_view(), name='question_detail_api'),
    path('questions/<uuid:question_id>/options/', QuestionOptionsAPIView.as_view(), name='question_options_api'),
    path('questionnaire-image/upload/', QuestionnaireImageUploadView.as_view(), name='questionnaire_image_upload'),
    # 客户笔记 API
    path('clients/<uuid:client_id>/notes/', ClientNotesAPIView.as_view(), name='client_notes_api'),
    path('clients/<uuid:client_id>/notes/<uuid:note_id>/', ClientNotesAPIView.as_view(), name='client_note_detail_api'),
    # 客户负责人 API
    path('clients/<uuid:client_id>/coordinator/', ClientCoordinatorAPIView.as_view(), name='client_coordinator'),
    # 客户端认证 API
    path('clients/register/', client_register, name='client_register'),
    path('clients/login/', client_login, name='client_login'),
    path('clients/profile/', client_profile, name='client_profile'),
    path('clients/logout/', client_logout, name='client_logout'),
    path('clients/verify/<str:token_key>/', client_verify, name='client_verify'),
    path('clients/resend-verification/', client_resend_verification, name='client_resend_verification'),
    # 客户端列表 API
    path('clients/list/', client_list, name='client_list'),
    # 客户端问卷与答案 API（需客户 Token）
    path('clients/questionnaire-sections/', client_questionnaire_sections, name='client_questionnaire_sections'),
    path('clients/questions/', client_questions_by_section, name='client_questions_by_section'),
    path('clients/answers/', client_my_answers, name='client_my_answers'),
    path('clients/answers/submit/', client_submit_answers, name='client_submit_answers'),
    # 邮编查询（国家/城市，供注册等使用）
    path('postal-lookup/', postal_lookup, name='postal_lookup'),
    # 允许的国家列表（供注册、筛选下拉使用）
    path('countries/', countries_list, name='countries_list'),
    # 会员付费 Stripe
    path('clients/checkout-membership/', checkout_membership, name='checkout_membership'),
    path('clients/confirm-membership/', confirm_membership, name='confirm_membership'),
    path('stripe-webhook/', stripe_webhook, name='stripe_webhook'),
    # 导出客户 Excel
    path('export-clients-excel/', ExportClientsExcelView.as_view(), name='export_clients_excel'),
    # 期望问卷问题 API
    path('expectation-questions/', ExpectationQuestionAPIView.as_view(), name='expectation_question_api'),
    path('expectation-questions/<uuid:reference_id>/', ExpectationQuestionAPIView.as_view(), name='expectation_question_api_detail'),
    path('expectation-questions/<uuid:reference_id>/config/', ExpectationQuestionConfigAPIView.as_view(), name='expectation_question_config_api'),
    # 可用问题列表 API
    path('available-questions/', AvailableQuestionsAPIView.as_view(), name='available_questions_api'),
    # 邮件 API
    path('email/send/', SendEmailAPIView.as_view(), name='send_email_api'),
    path('email/clients/', GetFilteredClientsAPIView.as_view(), name='get_filtered_clients_api'),
]
