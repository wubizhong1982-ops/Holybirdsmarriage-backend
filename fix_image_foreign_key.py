#!/usr/bin/env python
"""
修复图片外键约束问题
"""
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.db import connection, transaction
from django.db.models import Q

def fix_image_foreign_keys():
    """修复图片外键约束问题"""
    print("🔍 检查数据库中的图片相关表...")
    
    with connection.cursor() as cursor:
        # 检查所有图片相关的表
        cursor.execute("""
            SELECT table_name, column_name, constraint_name 
            FROM information_schema.key_column_usage 
            WHERE referenced_table_name = 'wagtailimages_image'
            ORDER BY table_name, column_name;
        """)
        
        foreign_keys = cursor.fetchall()
        print(f"找到 {len(foreign_keys)} 个引用 wagtailimages_image 的外键:")
        for fk in foreign_keys:
            print(f"  表: {fk[0]}, 列: {fk[1]}, 约束: {fk[2]}")
        
        print("\n🔍 检查数据完整性...")
        
        # 检查pages_activitypage表中的问题数据
        cursor.execute("""
            SELECT pa.id, pa.cover_image_id, wi.id as image_exists
            FROM pages_activitypage pa
            LEFT JOIN wagtailimages_image wi ON pa.cover_image_id = wi.id
            WHERE pa.cover_image_id IS NOT NULL AND wi.id IS NULL;
        """)
        
        broken_refs = cursor.fetchall()
        print(f"找到 {len(broken_refs)} 个损坏的外键引用:")
        for ref in broken_refs:
            print(f"  Page ID: {ref[0]}, Cover Image ID: {ref[1]} (不存在)")
        
        if broken_refs:
            print("\n🔧 修复损坏的外键引用...")
            
            with transaction.atomic():
                # 将损坏的外键引用设置为NULL
                cursor.execute("""
                    UPDATE pages_activitypage 
                    SET cover_image_id = NULL 
                    WHERE cover_image_id IS NOT NULL 
                    AND cover_image_id NOT IN (SELECT id FROM wagtailimages_image);
                """)
                
                affected_rows = cursor.rowcount
                print(f"✅ 已修复 {affected_rows} 个损坏的外键引用")
        
        print("\n🔍 检查其他可能的图片外键问题...")
        
        # 检查其他表的外键引用
        for table_name, column_name, constraint_name in foreign_keys:
            if table_name == 'pages_activitypage':
                continue
                
            cursor.execute(f"""
                SELECT COUNT(*) 
                FROM {table_name} t
                LEFT JOIN wagtailimages_image wi ON t.{column_name} = wi.id
                WHERE t.{column_name} IS NOT NULL AND wi.id IS NULL;
            """)
            
            broken_count = cursor.fetchone()[0]
            if broken_count > 0:
                print(f"⚠️  表 {table_name}.{column_name} 有 {broken_count} 个损坏的外键引用")
                
                # 修复这个表的外键引用
                with transaction.atomic():
                    cursor.execute(f"""
                        UPDATE {table_name} 
                        SET {column_name} = NULL 
                        WHERE {column_name} IS NOT NULL 
                        AND {column_name} NOT IN (SELECT id FROM wagtailimages_image);
                    """)
                    
                    affected_rows = cursor.rowcount
                    print(f"✅ 已修复表 {table_name} 中的 {affected_rows} 个损坏的外键引用")
        
        print("\n✅ 外键修复完成！")

if __name__ == "__main__":
    fix_image_foreign_keys()
