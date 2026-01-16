from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ActivityPageViewSet, ClientNotesAPIView
# 问题管理视图从 pages 应用导入
from holy_marriage_backend.pages.views import QuestionAPIView
# 客户认证API
from holy_marriage_backend.business.api.views import (
    client_register, client_login, client_logout, client_profile,
    client_verify, client_resend_verification
)

router = DefaultRouter()
router.register(r'activities', ActivityPageViewSet)

app_name = 'business'
urlpatterns = [
    path('', include(router.urls)),
    # 客户认证API
    path('clients/register/', client_register, name='client_register'),
    path('clients/login/', client_login, name='client_login'),
    path('clients/logout/', client_logout, name='client_logout'),
    path('clients/profile/', client_profile, name='client_profile'),
    path('clients/verify/<str:token_key>/', client_verify, name='client_verify'),
    path('clients/resend-verification/', client_resend_verification, name='client_resend_verification'),
    # 问题管理 API - 使用手动路由，不使用 ViewSet
    path('questions/', QuestionAPIView.as_view(), name='questions_api'),
    path('questions/<uuid:question_id>/', QuestionAPIView.as_view(), name='question_detail_api'),
    # 客户笔记 API
    path('clients/<uuid:client_id>/notes/', ClientNotesAPIView.as_view(), name='client_notes_api'),
    path('clients/<uuid:client_id>/notes/<uuid:note_id>/', ClientNotesAPIView.as_view(), name='client_note_detail_api'),
]
