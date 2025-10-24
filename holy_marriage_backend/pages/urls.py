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
    # 注意：移除了activity/路径，让Wagtail处理ActivityPage的路由
    # ActivityPage作为ActivitiesPage的子页面，URL应该是 /activities/ACT_20251024024542_c00c75d1/
    # 注意：移除了activities/路径，让Wagtail处理ActivitiesPage的路由
    # 静态页面路径 - 放在最后，避免匹配活动页面
    path('<str:slug>/', StaticPageDetailView.as_view(), name='static_detail'),
]
