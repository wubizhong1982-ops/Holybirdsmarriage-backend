from allauth.account.decorators import secure_admin_login
from django.conf import settings
from django.contrib import admin
from django.contrib.auth import admin as auth_admin
from django.utils.translation import gettext_lazy as _

from .forms import UserAdminChangeForm
from .forms import UserAdminCreationForm
from .models import User

if settings.DJANGO_ADMIN_FORCE_ALLAUTH:
    # Force the `admin` sign in process to go through the `django-allauth` workflow:
    # https://docs.allauth.org/en/latest/common/admin.html#admin
    admin.autodiscover()
    admin.site.login = secure_admin_login(admin.site.login)  # type: ignore[method-assign]


@admin.register(User)
class UserAdmin(auth_admin.UserAdmin):
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("name",)}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_admin_approved",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    list_display = ["email", "name", "is_admin_approved", "is_staff", "is_superuser", "is_active"]
    list_filter = ["is_active", "is_admin_approved", "is_staff", "is_superuser", "date_joined"]
    search_fields = ["name", "email"]
    ordering = ["id"]
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2"),
            },
        ),
    )
    
    def approve_user(self, request, queryset):
        """Approve selected users and set is_staff=True"""
        updated = queryset.update(is_admin_approved=True, is_staff=True)
        self.message_user(request, f"{updated} users were successfully approved.")
    approve_user.short_description = "Approve selected users"
    
    def reject_user(self, request, queryset):
        """Reject selected users"""
        updated = queryset.update(is_admin_approved=False, is_staff=False)
        self.message_user(request, f"{updated} users were rejected.")
    reject_user.short_description = "Reject selected users"
    
    actions = [approve_user, reject_user]
