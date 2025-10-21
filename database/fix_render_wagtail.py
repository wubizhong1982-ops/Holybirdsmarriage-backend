#!/usr/bin/env python3
"""
修复Render上Wagtail数据库结构问题
解决 submitted_for_moderation 字段缺失的问题
"""

import psycopg2
from datetime import datetime

# Render数据库连接信息
RENDER_DB_CONFIG = {
    'host': 'dpg-d3rhu7hr0fns73dlld60-a.oregon-postgres.render.com',
    'port': 5432,
    'database': 'holy_marriage_db',
    'user': 'root',
    'password': 'LFMnloJTnMZyFY50penoJB62kD0K3TYh'
}

def check_wagtail_tables():
    """检查Wagtail表结构"""
    print("🔍 检查Wagtail表结构...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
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
        
    finally:
        cursor.close()
        conn.close()

def fix_submitted_for_moderation_field():
    """修复 submitted_for_moderation 字段"""
    print("\n🔧 修复 submitted_for_moderation 字段...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        # 开始事务
        conn.autocommit = False
        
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
        
        # 提交事务
        conn.commit()
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def fix_other_wagtail_issues():
    """修复其他可能的Wagtail问题"""
    print("\n🔧 修复其他Wagtail问题...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        conn.autocommit = False
        
        # 检查并修复其他可能缺失的字段
        fixes = [
            {
                'table': 'wagtailcore_revision',
                'column': 'approved_go_live_at',
                'sql': 'ALTER TABLE wagtailcore_revision ADD COLUMN approved_go_live_at TIMESTAMP WITH TIME ZONE NULL;'
            },
            {
                'table': 'wagtailcore_revision',
                'column': 'go_live_at',
                'sql': 'ALTER TABLE wagtailcore_revision ADD COLUMN go_live_at TIMESTAMP WITH TIME ZONE NULL;'
            }
        ]
        
        for fix in fixes:
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = %s AND column_name = %s;
            """, (fix['table'], fix['column']))
            
            if not cursor.fetchone():
                print(f"➕ 添加 {fix['table']}.{fix['column']} 字段...")
                cursor.execute(fix['sql'])
                print(f"✅ {fix['column']} 字段已添加")
            else:
                print(f"✅ {fix['table']}.{fix['column']} 字段已存在")
        
        conn.commit()
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def verify_fix():
    """验证修复结果"""
    print("\n🔍 验证修复结果...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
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
    finally:
        cursor.close()
        conn.close()

def main():
    print("🔧 Render Wagtail数据库结构修复工具")
    print("=" * 60)
    print(f"目标数据库: {RENDER_DB_CONFIG['host']}:{RENDER_DB_CONFIG['port']}/{RENDER_DB_CONFIG['database']}")
    print("=" * 60)
    
    try:
        # 检查表结构
        field_exists, columns = check_wagtail_tables()
        
        # 修复 submitted_for_moderation 字段
        if fix_submitted_for_moderation_field():
            print("✅ submitted_for_moderation 字段修复成功")
        else:
            print("❌ submitted_for_moderation 字段修复失败")
            return False
        
        # 修复其他Wagtail问题
        if fix_other_wagtail_issues():
            print("✅ 其他Wagtail问题修复成功")
        else:
            print("❌ 其他Wagtail问题修复失败")
            return False
        
        # 验证修复结果
        if verify_fix():
            print("\n🎉 Wagtail数据库结构修复完成!")
            print("\n📋 修复内容:")
            print("  - 添加了 submitted_for_moderation 字段")
            print("  - 添加了 approved_go_live_at 字段")
            print("  - 添加了 go_live_at 字段")
            print("  - 修复了所有null值")
            return True
        else:
            print("\n⚠️  修复可能不完整，请手动检查")
            return False
            
    except Exception as e:
        print(f"\n❌ 修复过程失败: {e}")
        return False

if __name__ == "__main__":
    if main():
        print("\n✅ 现在可以尝试重新访问Wagtail CMS页面")
        exit(0)
    else:
        print("\n❌ 修复失败，请检查错误信息")
        exit(1)
