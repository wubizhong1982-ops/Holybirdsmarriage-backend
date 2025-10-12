from allauth.account.decorators import secure_admin_login
from django.conf import settings
from django.contrib import admin
from django.contrib.auth import admin as auth_admin
from django.contrib.auth.models import Group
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
    list_display = ["email", "name", "is_admin_approved", "is_staff", "is_superuser", "is_active", "get_user_roles"]
    list_filter = ["is_active", "is_admin_approved", "is_staff", "is_superuser", "groups", "date_joined"]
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
    
    def assign_editor_permissions(self, request, queryset):
        """Assign editor permissions to selected users"""
        try:
            # 使用已存在的Editors组
            editor_group = Group.objects.get(name='Editors')
        except Group.DoesNotExist:
            self.message_user(request, "Editors group not found. Please create it first.", level='ERROR')
            return
        
        # 将选中的用户添加到Editors组
        assigned_count = 0
        for user in queryset:
            if not user.groups.filter(name='Editors').exists():
                user.groups.add(editor_group)
                assigned_count += 1
        
        self.message_user(
            request, 
            f"Editor permissions assigned to {assigned_count} users."
        )
    assign_editor_permissions.short_description = "Assign editor permissions"
    
    def remove_editor_permissions(self, request, queryset):
        """Remove editor permissions from selected users"""
        try:
            editor_group = Group.objects.get(name='Editors')
            removed_count = 0
            for user in queryset:
                if user.groups.filter(name='Editors').exists():
                    user.groups.remove(editor_group)
                    removed_count += 1
            
            self.message_user(
                request, 
                f"Editor permissions removed from {removed_count} users."
            )
        except Group.DoesNotExist:
            self.message_user(request, "Editors group not found.", level='ERROR')
    remove_editor_permissions.short_description = "Remove editor permissions"
    
    def assign_editor_and_approve(self, request, queryset):
        """Approve users and assign editor permissions"""
        try:
            # 使用已存在的Editors组
            editor_group = Group.objects.get(name='Editors')
        except Group.DoesNotExist:
            self.message_user(request, "Editors group not found. Please create it first.", level='ERROR')
            return
        
        # 更新用户状态并分配权限
        updated = queryset.update(is_admin_approved=True, is_staff=True)
        
        assigned_count = 0
        for user in queryset:
            if not user.groups.filter(name='Editors').exists():
                user.groups.add(editor_group)
                assigned_count += 1
        
        self.message_user(
            request, 
            f"{updated} users approved and {assigned_count} users assigned editor permissions."
        )
    assign_editor_and_approve.short_description = "Approve and assign editor permissions"
    
    def get_user_roles(self, obj):
        """Display user roles/groups in the admin list"""
        if obj.is_superuser:
            return "Superuser"
        
        groups = obj.groups.all()
        if not groups.exists():
            return "No roles"
        
        # 获取组名并格式化显示
        group_names = [group.name for group in groups]
        return ", ".join(group_names)
    get_user_roles.short_description = "Roles"
    get_user_roles.admin_order_field = "groups__name"
    
    actions = [
        approve_user, 
        reject_user, 
        assign_editor_permissions, 
        remove_editor_permissions,
        assign_editor_and_approve
    ]
