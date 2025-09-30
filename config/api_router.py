from django.conf import settings
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from holy_marriage_backend.users.api.views import UserViewSet

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("users", UserViewSet)

app_name = "api"
urlpatterns = [
    path("", include(router.urls)),
    # Pages API (Wagtail content)
    path("pages/", include("holy_marriage_backend.pages.urls")),
    # Business API (Django models)
    path("business/", include("holy_marriage_backend.business.urls")),
]
