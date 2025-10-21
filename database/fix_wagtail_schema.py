#!/usr/bin/env python3
"""
修复Wagtail数据库结构问题
解决 submitted_for_moderation 字段缺失的问题
"""

import os
import sys
import django
from pathlib import Path

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')
django.setup()

from django.db import connection, transaction
from django.core.management import call_command

def check_wagtail_tables():
    """检查Wagtail表结构"""
    print("🔍 检查Wagtail表结构...")
    
    with connection.cursor() as cursor:
        # 检查 wagtailcore_revision 表
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'wagtailcore_revision' 
            ORDER BY ordinal_position;
        """)
        columns = cursor.fetchall()
        
        print("\n📋 wagtailcore_revision 表结构:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]} (nullable: {col[2]}, default: {col[3]})")
        
        # 检查是否存在 submitted_for_moderation 字段
        submitted_field_exists = any(col[0] == 'submitted_for_moderation' for col in columns)
        print(f"\n📊 submitted_for_moderation 字段存在: {submitted_field_exists}")
        
        return submitted_field_exists, columns

def fix_submitted_for_moderation_field():
    """修复 submitted_for_moderation 字段"""
    print("\n🔧 修复 submitted_for_moderation 字段...")
    
    with connection.cursor() as cursor:
        try:
            # 检查字段是否存在
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'wagtailcore_revision' 
                AND column_name = 'submitted_for_moderation';
            """)
            
            field_exists = cursor.fetchone() is not None
            
            if not field_exists:
                print("➕ 添加 submitted_for_moderation 字段...")
                cursor.execute("""
                    ALTER TABLE wagtailcore_revision 
                    ADD COLUMN submitted_for_moderation BOOLEAN DEFAULT FALSE NOT NULL;
                """)
                print("✅ submitted_for_moderation 字段已添加")
            else:
                print("✅ submitted_for_moderation 字段已存在")
                
                # 检查是否有null值
                cursor.execute("""
                    SELECT COUNT(*) FROM wagtailcore_revision 
                    WHERE submitted_for_moderation IS NULL;
                """)
                null_count = cursor.fetchone()[0]
                
                if null_count > 0:
                    print(f"🔧 修复 {null_count} 个null值...")
                    cursor.execute("""
                        UPDATE wagtailcore_revision 
                        SET submitted_for_moderation = FALSE 
                        WHERE submitted_for_moderation IS NULL;
                    """)
                    print("✅ null值已修复")
                else:
                    print("✅ 没有null值需要修复")
            
            return True
            
        except Exception as e:
            print(f"❌ 修复失败: {e}")
            return False

def run_wagtail_migrations():
    """运行Wagtail迁移"""
    print("\n🚀 运行Wagtail迁移...")
    
    wagtail_apps = [
        'wagtailcore',
        'wagtailadmin', 
        'wagtailusers',
        'wagtailimages',
        'wagtaildocs',
        'wagtailsearch',
        'wagtailforms',
        'wagtailredirects',
        'wagtailembeds',
        'wagtailsites',
        'wagtailsnippets',
        'modelcluster',
        'taggit'
    ]
    
    for app in wagtail_apps:
        try:
            print(f"迁移 {app}...")
            call_command('migrate', app, verbosity=1, interactive=False)
            print(f"✅ {app} 迁移完成")
        except Exception as e:
            print(f"❌ {app} 迁移失败: {e}")
            # 继续执行其他迁移

def verify_fix():
    """验证修复结果"""
    print("\n🔍 验证修复结果...")
    
    with connection.cursor() as cursor:
        try:
            # 检查字段是否存在且没有null值
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_rows,
                    COUNT(submitted_for_moderation) as non_null_count
                FROM wagtailcore_revision;
            """)
            result = cursor.fetchone()
            
            print(f"📊 wagtailcore_revision 表:")
            print(f"  - 总行数: {result[0]}")
            print(f"  - 非null行数: {result[1]}")
            
            if result[0] == result[1]:
                print("✅ 所有行的 submitted_for_moderation 字段都有值")
                return True
            else:
                print("❌ 仍有null值存在")
                return False
                
        except Exception as e:
            print(f"❌ 验证失败: {e}")
            return False

def main():
    print("🔧 Wagtail数据库结构修复工具")
    print("=" * 60)
    
    try:
        # 检查表结构
        field_exists, columns = check_wagtail_tables()
        
        # 修复字段
        if fix_submitted_for_moderation_field():
            print("✅ 字段修复成功")
        else:
            print("❌ 字段修复失败")
            return False
        
        # 运行Wagtail迁移
        run_wagtail_migrations()
        
        # 验证修复结果
        if verify_fix():
            print("\n🎉 Wagtail数据库结构修复完成!")
            return True
        else:
            print("\n⚠️  修复可能不完整，请手动检查")
            return False
            
    except Exception as e:
        print(f"\n❌ 修复过程失败: {e}")
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
