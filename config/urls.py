from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include
from django.urls import path
from django.views import defaults as default_views
from django.views.generic import TemplateView, RedirectView
from django.contrib.auth.views import LoginView
from drf_spectacular.views import SpectacularAPIView
from drf_spectacular.views import SpectacularSwaggerView
from rest_framework.authtoken.views import obtain_auth_token
from wagtail.admin import urls as wagtailadmin_urls
from wagtail import urls as wagtail_urls
from wagtail.documents import urls as wagtaildocs_urls
from holy_marriage_backend.pages.views import HomeView, TicketVerifyView

urlpatterns = [
    # 测试页面 - 不需要登录
    path("test/", TemplateView.as_view(template_name="pages/about.html"), name="test"),
    # 根路径 - 使用需要登录的管理首页
    path("", HomeView.as_view(), name="home"),
    # 关于页面
    path("about/", TemplateView.as_view(template_name="pages/about.html"), name="about"),
    # Django Admin, use {% url 'admin:index' %}
    path(settings.ADMIN_URL, admin.site.urls),
    # Wagtail CMS Admin
    path("cms/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    # User management
    path("users/", include("holy_marriage_backend.users.urls", namespace="users")),
    path("accounts/", include("allauth.urls")),
    # API URLS - must be before Wagtail URLs to avoid conflicts
    path("api/", include("config.api_router")),
    # DRF auth token
    path("api/auth-token/", obtain_auth_token, name="obtain_auth_token"),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="api-schema"),
        name="api-docs",
    ),
    # Business pages - sections/questions management
    path("business/", include("holy_marriage_backend.pages.urls")),
    # 活动门票核验（须在 Wagtail 之前注册）
    path(
        "ticket/<str:ticket_token>/",
        TicketVerifyView.as_view(),
        name="ticket_verify",
    ),
    # Wagtail pages - must be after API URLs to avoid conflicts
    path("", include(wagtail_urls)),
    # Your stuff: custom urls includes go here
    # ...
    # Media files (only serve locally if not using cloud storage)
    *([] if not settings.MEDIA_ROOT else static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)),
]

if settings.DEBUG:
    # This allows the error pages to be debugged during development, just visit
    # these url in browser to see how these error pages look like.
    urlpatterns += [
        path(
            "400/",
            default_views.bad_request,
            kwargs={"exception": Exception("Bad Request!")},
        ),
        path(
            "403/",
            default_views.permission_denied,
            kwargs={"exception": Exception("Permission Denied")},
        ),
        path(
            "404/",
            default_views.page_not_found,
            kwargs={"exception": Exception("Page not Found")},
        ),
        path("500/", default_views.server_error),
    ]
    if "debug_toolbar" in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns = [
            path("__debug__/", include(debug_toolbar.urls)),
            *urlpatterns,
        ]
