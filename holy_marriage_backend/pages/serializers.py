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


class ActivityPageSerializer(serializers.ModelSerializer):
    full_url = serializers.SerializerMethodField()
    
    class Meta:
        model = ActivityPage
        fields = [
            'id', 'activity_id', 'title', 'title_en', 'slug', 
            'activity_type', 'summary', 'summary_en', 
            'start_date', 'end_date', 'location', 'cost', 
            'cover_image', 'content', 'content_en',
            'first_published_at', 'last_published_at', 'full_url'
        ]
    
    def get_full_url(self, obj):
        """获取活动的完整URL"""
        request = self.context.get('request')
        return obj.get_full_url(request)


class StaticPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaticPage
        fields = [
            'id', 'title', 'slug', 'content', 'content_en', 'summary', 'cover_image',
            'first_published_at', 'last_published_at'
        ]