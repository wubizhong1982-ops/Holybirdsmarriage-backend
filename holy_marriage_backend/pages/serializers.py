from rest_framework import serializers
from .models import HomePage, ActivityPage, StaticPage, ContentModule


class ContentModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentModule
        fields = ['id', 'title', 'content', 'is_active', 'created_at', 'updated_at']


class HomePageSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomePage
        fields = [
            'id', 'title', 'slug', 'hero_title', 'hero_subtitle', 
            'hero_image', 'body', 'first_published_at', 'last_published_at'
        ]


def _activity_page_path(obj, request):
    if request is not None:
        url = obj.get_url(request=request)
        if url:
            return url
    return obj.url or ''


class ActivityPageListSerializer(serializers.ModelSerializer):
    """活动列表（轻量字段，不含正文 StreamField）"""
    path = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = ActivityPage
        fields = [
            'id', 'activity_id', 'title', 'title_en', 'slug',
            'activity_type', 'start_date', 'end_date',
            'path', 'cover_image_url',
        ]

    def get_path(self, obj):
        return _activity_page_path(obj, self.context.get('request'))

    def get_cover_image_url(self, obj):
        if not obj.cover_image_id:
            return None
        try:
            return obj.cover_image.file.url
        except (ValueError, AttributeError):
            return None


class ActivityPageSerializer(serializers.ModelSerializer):
    path = serializers.SerializerMethodField()

    class Meta:
        model = ActivityPage
        fields = [
            'id', 'activity_id', 'title', 'title_en', 'slug',
            'activity_type', 'summary', 'summary_en',
            'start_date', 'end_date', 'location', 'cost',
            'cover_image', 'content', 'content_en',
            'first_published_at', 'last_published_at', 'path',
        ]

    def get_path(self, obj):
        return _activity_page_path(obj, self.context.get('request'))


class StaticPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaticPage
        fields = [
            'id', 'title', 'slug', 'content', 'content_en', 'summary', 'cover_image',
            'first_published_at', 'last_published_at'
        ]