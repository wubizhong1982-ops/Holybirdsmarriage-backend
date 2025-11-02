from rest_framework import serializers
from holy_marriage_backend.pages.models import ActivityPage
from holy_marriage_backend.business.models import Questions, QuestionnaireSections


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


class QuestionSerializer(serializers.ModelSerializer):
    """问题序列化器"""
    
    class Meta:
        model = Questions
        fields = [
            'id', 'questionnaire', 'section', 'order_index', 'prompt',
            'question_type', 'is_required', 'placeholder', 'config',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """验证配置"""
        question_type = data.get('question_type')
        config = data.get('config')
        
        # 如果是选择题，必须要有config选项
        if question_type in ['single_choice', 'multi_choice']:
            if not config or 'options' not in config:
                raise serializers.ValidationError({
                    'config': '选择题必须有选项配置'
                })
        
        return data

