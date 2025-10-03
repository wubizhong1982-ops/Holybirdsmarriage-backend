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
            'hero_image', 'content', 'first_published_at', 'last_published_at'
        ]


class ActivityPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityPage
        fields = [
            'id', 'title', 'slug', 'activity_type', 'summary', 
            'start_date', 'end_date', 'location', 'cost', 
            'cover_image', 'content', 'first_published_at', 'last_published_at'
        ]


class StaticPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaticPage
        fields = [
            'id', 'title', 'slug', 'content', 
            'first_published_at', 'last_published_at'
        ]

