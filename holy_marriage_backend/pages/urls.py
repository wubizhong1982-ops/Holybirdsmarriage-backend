from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HomeView, HomePageViewSet, ActivityPageViewSet, StaticPageViewSet, ContentModuleViewSet, ActivityPageDetailView, StaticPageDetailView

router = DefaultRouter()
router.register(r'homepage', HomePageViewSet)
router.register(r'activities', ActivityPageViewSet)
router.register(r'static-pages', StaticPageViewSet)
router.register(r'content-modules', ContentModuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('home/', HomeView.as_view(), name='home'),
    # 活动页面路径 - 使用更具体的模式匹配，放在静态页面之前
    path('activity/<str:activity_id>/', ActivityPageDetailView.as_view(), name='activity_detail'),
    path('activity/<str:activity_id>/en/', ActivityPageDetailView.as_view(), {'language': 'en'}, name='activity_detail_en'),
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
    path('<str:slug>/en/', StaticPageDetailView.as_view(), {'language': 'en'}, name='static_detail_en'),
]
