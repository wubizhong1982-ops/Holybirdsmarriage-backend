from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    HomeView,
    HomePageViewSet,
    ActivityPageViewSet,
    StaticPageViewSet,
    ContentModuleViewSet,
    ActivityPageDetailView,
    StaticPageDetailView,
    QuestionsManagementView,
    ExpectationQuestionsManagementView,
    EmailComposeView,
    MeetingQuestionnaireSectionCreateView,
    MeetingQuestionnaireSectionDeleteView,
)
from .client_static_views import (
    AboutPublicAPIView,
    ClientStaticAboutEditView,
    ClientStaticLegalEditView,
    ClientStaticHubView,
    ClientStaticSuccessStoriesEditView,
    LegalPublicAPIView,
    RedirectLegacySuccessStoriesAdminView,
    SuccessStoriesPublicAPIView,
)
from holy_marriage_backend.business.views import ClientNotesView, ClientNotesPublicView

router = DefaultRouter()
router.register(r'homepage', HomePageViewSet)
router.register(r'activities', ActivityPageViewSet)  # 活动API路由
router.register(r'static-pages', StaticPageViewSet)
router.register(r'content-modules', ContentModuleViewSet)

app_name = 'pages'

urlpatterns = [
    path('success-stories/', SuccessStoriesPublicAPIView.as_view(), name='success_stories_public'),
    path('about/', AboutPublicAPIView.as_view(), name='about_public'),
    path('legal/', LegalPublicAPIView.as_view(), name='legal_public'),
    path('', include(router.urls)),
    path('home/', HomeView.as_view(), name='home'),
    path(
        'meeting-questionnaire/sections/create/',
        MeetingQuestionnaireSectionCreateView.as_view(),
        name='meeting_section_create',
    ),
    path(
        'meeting-questionnaire/sections/<uuid:section_id>/delete/',
        MeetingQuestionnaireSectionDeleteView.as_view(),
        name='meeting_section_delete',
    ),
    # 问题管理页面
    path('sections/<uuid:section_id>/questions/', QuestionsManagementView.as_view(), name='manage_questions'),
    # 期望问卷问题管理页面
    path('sections/<uuid:section_id>/expectation-questions/', ExpectationQuestionsManagementView.as_view(), name='manage_expectation_questions'),
    # 客户笔记页面
    path('clients/<uuid:client_id>/notes/', ClientNotesView.as_view(), name='client_notes'),
    path(
        'clients/<uuid:client_id>/notes/public-view/',
        ClientNotesPublicView.as_view(),
        name='client_notes_public',
    ),
    # 邮件编辑页面
    path('email/compose/', EmailComposeView.as_view(), name='email_compose'),
    path('client-static/', ClientStaticHubView.as_view(), name='client_static_hub'),
    path(
        'client-static/success-stories/edit/',
        ClientStaticSuccessStoriesEditView.as_view(),
        name='client_static_success_stories_edit',
    ),
    path(
        'client-static/about/edit/',
        ClientStaticAboutEditView.as_view(),
        name='client_static_about_edit',
    ),
    path(
        'client-static/legal/edit/',
        ClientStaticLegalEditView.as_view(),
        name='client_static_legal_edit',
    ),
    path(
        'client-static/success-stories/',
        RedirectLegacySuccessStoriesAdminView.as_view(),
        name='client_static_success_stories_legacy_redirect',
    ),
    # 注意：移除了activity/路径，让Wagtail处理ActivityPage的路由
    # ActivityPage作为ActivitiesPage的子页面，URL应该是 /activities/ACT_20251024024542_c00c75d1/
    # 注意：移除了activities/路径，让Wagtail处理ActivitiesPage的路由
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
]
