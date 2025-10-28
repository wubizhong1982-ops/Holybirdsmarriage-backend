from rest_framework import serializers
from holy_marriage_backend.pages.models import ActivityPage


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

