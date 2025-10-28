from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ActivityPageViewSet

router = DefaultRouter()
router.register(r'activities', ActivityPageViewSet)

app_name = 'business'
urlpatterns = [
    path('', include(router.urls)),
]
