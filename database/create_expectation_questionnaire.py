#!/usr/bin/env python
"""
创建期望问卷初始化脚本
用于创建期望问卷和它的唯一章节
"""

import os
import sys
import django
import uuid
from datetime import datetime

# 设置Django环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.db import connection
from django.db.models import Max
from holy_marriage_backend.business.models import Questionnaires, QuestionnaireSections


def create_expectation_questionnaire():
    """创建期望问卷和章节"""
    
    print("=" * 60)
    print("创建期望问卷")
    print("=" * 60)
    
    # 检查期望问卷是否已存在
    existing_questionnaire = Questionnaires.objects.filter(name='expectation_questionnaire').first()
    
    if existing_questionnaire:
        print(f"✓ 期望问卷已存在: {existing_questionnaire.cn_name or existing_questionnaire.name}")
        questionnaire_id = existing_questionnaire.id
    else:
        # 创建期望问卷
        questionnaire_id = uuid.uuid4()
        now = datetime.now()
        
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO questionnaires 
                (id, name, cn_name, description, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, [
                questionnaire_id,
                'expectation_questionnaire',
                '期望问卷',
                '用户填写期望匹配对象条件的问卷',
                True,
                now,
                now
            ])
        
        print(f"✓ 创建期望问卷成功: ID = {questionnaire_id}")
    
    # 检查期望问卷的章节是否已存在
    existing_section = QuestionnaireSections.objects.filter(
        questionnaire_id=questionnaire_id,
        key='expectation_section'
    ).first()
    
    if existing_section:
        print(f"✓ 期望问卷章节已存在: {existing_section.cn_name or existing_section.name}")
        section_id = existing_section.id
    else:
        # 创建期望问卷的唯一章节
        section_id = uuid.uuid4()
        now = datetime.now()
        
        # 获取当前最大的order_index
        max_order = QuestionnaireSections.objects.filter(
            questionnaire_id=questionnaire_id
        ).aggregate(max_order=Max('order_index'))['max_order'] or 0
        
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO questionnaire_sections 
                (id, questionnaire_id, key, name, cn_name, order_index, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, [
                section_id,
                questionnaire_id,
                'expectation_section',
                'Expectation Section',
                '期望条件',
                max_order + 1,
                True,
                now,
                now
            ])
        
        print(f"✓ 创建期望问卷章节成功: ID = {section_id}")
    
    print("=" * 60)
    print("期望问卷初始化完成！")
    print(f"问卷ID: {questionnaire_id}")
    print(f"章节ID: {section_id}")
    print("=" * 60)
    
    return questionnaire_id, section_id


if __name__ == '__main__':
    try:
        create_expectation_questionnaire()
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

