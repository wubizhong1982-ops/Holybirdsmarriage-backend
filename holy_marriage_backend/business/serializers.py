from rest_framework import serializers
from holy_marriage_backend.pages.models import ActivityPage
from holy_marriage_backend.business.models import (
    Questions, QuestionnaireSections, 
    ExpectationQuestionReference, ExpectationQuestionConfig
)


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
        
        # 如果是整数类型，必须要有min和max
        if question_type == 'integer':
            if not config or 'min' not in config or 'max' not in config:
                raise serializers.ValidationError({
                    'config': '整数类型必须提供最小值和最大值'
                })
            try:
                min_val = int(config['min'])
                max_val = int(config['max'])
                if min_val >= max_val:
                    raise serializers.ValidationError({
                        'config': '最小值必须小于最大值'
                    })
            except (ValueError, TypeError):
                raise serializers.ValidationError({
                    'config': '最小值和最大值必须是有效整数'
                })
        
        return data


class ExpectationQuestionConfigSerializer(serializers.ModelSerializer):
    """期望条件配置序列化器"""
    
    class Meta:
        model = ExpectationQuestionConfig
        fields = [
            'id', 'expectation_reference', 'number_min', 'number_max',
            'custom_options', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """验证配置数据"""
        number_min = data.get('number_min')
        number_max = data.get('number_max')
        custom_options = data.get('custom_options')
        
        # 如果提供了数字范围，验证其有效性
        if number_min is not None or number_max is not None:
            if number_min is None or number_max is None:
                raise serializers.ValidationError({
                    'number_min': '最小值和最大值必须同时提供',
                    'number_max': '最小值和最大值必须同时提供'
                })
            if number_min >= number_max:
                raise serializers.ValidationError({
                    'number_min': '最小值必须小于最大值',
                    'number_max': '最小值必须小于最大值'
                })
        
        # 验证自定义选项
        if custom_options:
            if not isinstance(custom_options, list):
                raise serializers.ValidationError({
                    'custom_options': '自定义选项必须是数组'
                })
            for idx, option in enumerate(custom_options):
                if not isinstance(option, dict):
                    raise serializers.ValidationError({
                        'custom_options': f'自定义选项 {idx + 1} 必须是对象'
                    })
                if not option.get('label') or not option.get('label_en'):
                    raise serializers.ValidationError({
                        'custom_options': f'自定义选项 {idx + 1}：中英文都必须填写'
                    })
                if not isinstance(option.get('covered_option_ids', []), list):
                    raise serializers.ValidationError({
                        'custom_options': f'自定义选项 {idx + 1}：covered_option_ids 必须是数组'
                    })
        
        return data


class ExpectationQuestionReferenceSerializer(serializers.ModelSerializer):
    """期望条件引用序列化器"""
    config = ExpectationQuestionConfigSerializer(read_only=True)
    
    class Meta:
        model = ExpectationQuestionReference
        fields = [
            'id', 'expectation_section', 'referenced_question', 'order_index',
            'config', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

