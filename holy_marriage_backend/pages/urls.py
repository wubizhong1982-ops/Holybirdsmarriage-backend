from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HomePageViewSet, ActivityPageViewSet, StaticPageViewSet, ContentModuleViewSet

router = DefaultRouter()
router.register(r'homepage', HomePageViewSet)
router.register(r'activities', ActivityPageViewSet)
router.register(r'static-pages', StaticPageViewSet)
router.register(r'content-modules', ContentModuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
