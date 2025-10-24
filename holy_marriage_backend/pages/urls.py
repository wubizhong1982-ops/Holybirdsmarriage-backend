from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HomeView, HomePageViewSet, ActivityPageViewSet, StaticPageViewSet, ContentModuleViewSet, ActivityPageDetailView, StaticPageDetailView

router = DefaultRouter()
router.register(r'homepage', HomePageViewSet)
router.register(r'api/activities', ActivityPageViewSet)  # 改为api/activities避免与Wagtail路由冲突
router.register(r'static-pages', StaticPageViewSet)
router.register(r'content-modules', ContentModuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('home/', HomeView.as_view(), name='home'),
    # 活动页面路径 - 使用更具体的模式匹配
    path('activity/<str:activity_id>/', ActivityPageDetailView.as_view(), name='activity_detail'),
    path('activity/<str:activity_id>/en/', ActivityPageDetailView.as_view(), {'language': 'en'}, name='activity_detail_en'),
    # 注意：移除了activities/路径，让Wagtail处理ActivitiesPage的路由
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
    path('<str:slug>/en/', StaticPageDetailView.as_view(), {'language': 'en'}, name='static_detail_en'),
]
