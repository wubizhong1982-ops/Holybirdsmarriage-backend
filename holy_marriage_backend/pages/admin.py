from django.contrib import admin
from .models import ContentModule


@admin.register(ContentModule)
class ContentModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title']
    readonly_fields = ['created_at', 'updated_at']

