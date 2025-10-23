#!/usr/bin/env python
"""
简单修复外键约束问题 - 直接连接数据库
"""
import psycopg
import os
from pathlib import Path

# 从环境变量文件读取数据库配置
def load_env_file():
    env_file = Path(".envs/.local/.django")
    env_vars = {}
    
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key] = value
    
    return env_vars

def fix_foreign_keys():
    """修复外键约束问题"""
    print("🔍 加载环境变量...")
    env_vars = load_env_file()
    
    # 数据库连接参数
    db_config = {
        'host': env_vars.get('POSTGRES_HOST'),
        'port': env_vars.get('POSTGRES_PORT', '5432'),
        'dbname': env_vars.get('POSTGRES_DB'),
        'user': env_vars.get('POSTGRES_USER'),
        'password': env_vars.get('POSTGRES_PASSWORD')
    }
    
    print(f"🔗 连接到数据库: {db_config['host']}:{db_config['port']}/{db_config['dbname']}")
    
    try:
        with psycopg.connect(**db_config) as conn:
            with conn.cursor() as cur:
                print("🔍 检查损坏的外键引用...")
                
                # 检查pages_activitypage表中的问题数据
                cur.execute("""
                    SELECT pa.id, pa.cover_image_id, wi.id as image_exists
                    FROM pages_activitypage pa
                    LEFT JOIN wagtailimages_image wi ON pa.cover_image_id = wi.id
                    WHERE pa.cover_image_id IS NOT NULL AND wi.id IS NULL;
                """)
                
                broken_refs = cur.fetchall()
                print(f"找到 {len(broken_refs)} 个损坏的外键引用:")
                for ref in broken_refs:
                    print(f"  Page ID: {ref[0]}, Cover Image ID: {ref[1]} (不存在)")
                
                if broken_refs:
                    print("\n🔧 修复损坏的外键引用...")
                    
                    # 将损坏的外键引用设置为NULL
                    cur.execute("""
                        UPDATE pages_activitypage 
                        SET cover_image_id = NULL 
                        WHERE cover_image_id IS NOT NULL 
                        AND cover_image_id NOT IN (SELECT id FROM wagtailimages_image);
                    """)
                    
                    affected_rows = cur.rowcount
                    print(f"✅ 已修复 {affected_rows} 个损坏的外键引用")
                    
                    # 提交事务
                    conn.commit()
                    print("✅ 事务已提交")
                else:
                    print("✅ 没有发现损坏的外键引用")
                
                print("\n🔍 检查其他可能的图片外键问题...")
                
                # 检查其他表的外键引用
                cur.execute("""
                    SELECT table_name, column_name, constraint_name 
                    FROM information_schema.key_column_usage 
                    WHERE referenced_table_name = 'wagtailimages_image'
                    AND table_name != 'pages_activitypage'
                    ORDER BY table_name, column_name;
                """)
                
                other_fks = cur.fetchall()
                
                for table_name, column_name, constraint_name in other_fks:
                    cur.execute(f"""
                        SELECT COUNT(*) 
                        FROM {table_name} t
                        LEFT JOIN wagtailimages_image wi ON t.{column_name} = wi.id
                        WHERE t.{column_name} IS NOT NULL AND wi.id IS NULL;
                    """)
                    
                    broken_count = cur.fetchone()[0]
                    if broken_count > 0:
                        print(f"⚠️  表 {table_name}.{column_name} 有 {broken_count} 个损坏的外键引用")
                        
                        # 修复这个表的外键引用
                        cur.execute(f"""
                            UPDATE {table_name} 
                            SET {column_name} = NULL 
                            WHERE {column_name} IS NOT NULL 
                            AND {column_name} NOT IN (SELECT id FROM wagtailimages_image);
                        """)
                        
                        affected_rows = cur.rowcount
                        print(f"✅ 已修复表 {table_name} 中的 {affected_rows} 个损坏的外键引用")
                
                conn.commit()
                print("\n✅ 所有外键修复完成！")
                
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = fix_foreign_keys()
    if success:
        print("\n🎉 外键修复成功！现在可以正常使用CMS了。")
    else:
        print("\n💥 外键修复失败，请检查错误信息。")
