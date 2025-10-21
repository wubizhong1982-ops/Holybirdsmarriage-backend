#!/usr/bin/env python3
"""
彻底修复Wagtail数据库约束问题
解决 submitted_for_moderation 字段的默认值约束问题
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

def check_current_constraints():
    """检查当前约束"""
    print("🔍 检查当前约束...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        # 检查 submitted_for_moderation 字段的约束
        cursor.execute("""
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default,
                character_maximum_length
            FROM information_schema.columns 
            WHERE table_name = 'wagtailcore_revision' 
            AND column_name = 'submitted_for_moderation';
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"📋 submitted_for_moderation 字段信息:")
            print(f"  - 类型: {result[1]}")
            print(f"  - 可空: {result[2]}")
            print(f"  - 默认值: {result[3]}")
            print(f"  - 最大长度: {result[4]}")
        else:
            print("❌ submitted_for_moderation 字段不存在")
            return False
        
        return True
        
    finally:
        cursor.close()
        conn.close()

def fix_submitted_for_moderation_constraint():
    """修复 submitted_for_moderation 字段约束"""
    print("\n🔧 修复 submitted_for_moderation 字段约束...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        conn.autocommit = False
        
        # 步骤1: 删除现有约束（如果存在）
        print("🗑️  删除现有约束...")
        try:
            cursor.execute("""
                ALTER TABLE wagtailcore_revision 
                DROP CONSTRAINT IF EXISTS wagtailcore_revision_submitted_for_moderation_check;
            """)
            print("✅ 现有约束已删除")
        except Exception as e:
            print(f"⚠️  删除约束时出错（可能不存在）: {e}")
        
        # 步骤2: 修改字段，添加默认值
        print("🔧 修改字段，添加默认值...")
        cursor.execute("""
            ALTER TABLE wagtailcore_revision 
            ALTER COLUMN submitted_for_moderation SET DEFAULT FALSE;
        """)
        print("✅ 默认值已设置")
        
        # 步骤3: 更新所有null值为FALSE
        print("🔧 更新所有null值...")
        cursor.execute("""
            UPDATE wagtailcore_revision 
            SET submitted_for_moderation = FALSE 
            WHERE submitted_for_moderation IS NULL;
        """)
        updated_rows = cursor.rowcount
        print(f"✅ 更新了 {updated_rows} 行")
        
        # 步骤4: 设置字段为NOT NULL
        print("🔧 设置字段为NOT NULL...")
        cursor.execute("""
            ALTER TABLE wagtailcore_revision 
            ALTER COLUMN submitted_for_moderation SET NOT NULL;
        """)
        print("✅ NOT NULL约束已设置")
        
        # 步骤5: 添加检查约束
        print("🔧 添加检查约束...")
        cursor.execute("""
            ALTER TABLE wagtailcore_revision 
            ADD CONSTRAINT wagtailcore_revision_submitted_for_moderation_check 
            CHECK (submitted_for_moderation IN (TRUE, FALSE));
        """)
        print("✅ 检查约束已添加")
        
        conn.commit()
        print("✅ 所有修改已提交")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def fix_other_wagtail_constraints():
    """修复其他Wagtail约束"""
    print("\n🔧 修复其他Wagtail约束...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        conn.autocommit = False
        
        # 修复 go_live_at 字段
        print("🔧 修复 go_live_at 字段...")
        cursor.execute("""
            ALTER TABLE wagtailcore_revision 
            ALTER COLUMN go_live_at SET DEFAULT NULL;
        """)
        print("✅ go_live_at 默认值已设置")
        
        # 修复 approved_go_live_at 字段
        print("🔧 修复 approved_go_live_at 字段...")
        cursor.execute("""
            ALTER TABLE wagtailcore_revision 
            ALTER COLUMN approved_go_live_at SET DEFAULT NULL;
        """)
        print("✅ approved_go_live_at 默认值已设置")
        
        conn.commit()
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def test_insert():
    """测试插入操作"""
    print("\n🧪 测试插入操作...")
    
    conn = psycopg2.connect(**RENDER_DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        conn.autocommit = False
        
        # 尝试插入一条测试记录
        cursor.execute("""
            INSERT INTO wagtailcore_revision (
                created_at, 
                content, 
                object_id, 
                content_type_id, 
                base_content_type_id, 
                object_str
            ) VALUES (
                NOW(), 
                '{"test": true}', 
                'test-1', 
                1, 
                1, 
                'test object'
            ) RETURNING id, submitted_for_moderation;
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"✅ 测试插入成功:")
            print(f"  - ID: {result[0]}")
            print(f"  - submitted_for_moderation: {result[1]}")
            
            # 删除测试记录
            cursor.execute("DELETE FROM wagtailcore_revision WHERE id = %s", (result[0],))
            print("✅ 测试记录已删除")
            
            conn.commit()
            return True
        else:
            print("❌ 测试插入失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试插入失败: {e}")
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
        # 检查字段约束
        cursor.execute("""
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default
            FROM information_schema.columns 
            WHERE table_name = 'wagtailcore_revision' 
            AND column_name = 'submitted_for_moderation';
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"📋 submitted_for_moderation 字段:")
            print(f"  - 类型: {result[1]}")
            print(f"  - 可空: {result[2]}")
            print(f"  - 默认值: {result[3]}")
            
            if result[2] == 'NO' and result[3] is not None:
                print("✅ 约束设置正确")
                return True
            else:
                print("❌ 约束设置不正确")
                return False
        else:
            print("❌ 字段不存在")
            return False
            
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def main():
    print("🔧 Wagtail数据库约束修复工具")
    print("=" * 60)
    print(f"目标数据库: {RENDER_DB_CONFIG['host']}:{RENDER_DB_CONFIG['port']}/{RENDER_DB_CONFIG['database']}")
    print("=" * 60)
    
    try:
        # 检查当前约束
        if not check_current_constraints():
            print("❌ 无法检查当前约束")
            return False
        
        # 修复 submitted_for_moderation 约束
        if not fix_submitted_for_moderation_constraint():
            print("❌ submitted_for_moderation 约束修复失败")
            return False
        
        # 修复其他约束
        if not fix_other_wagtail_constraints():
            print("❌ 其他约束修复失败")
            return False
        
        # 测试插入
        if not test_insert():
            print("❌ 插入测试失败")
            return False
        
        # 验证修复结果
        if not verify_fix():
            print("❌ 验证失败")
            return False
        
        print("\n🎉 Wagtail数据库约束修复完成!")
        print("\n📋 修复内容:")
        print("  - 设置了 submitted_for_moderation 的默认值为 FALSE")
        print("  - 设置了 submitted_for_moderation 为 NOT NULL")
        print("  - 添加了检查约束")
        print("  - 更新了所有null值")
        print("  - 测试插入成功")
        
        return True
        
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
