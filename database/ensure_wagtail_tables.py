#!/usr/bin/env python3
"""
确保Wagtail CMS表存在的简单脚本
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

from django.core.management import call_command
from django.db import connection

def check_table_exists(table_name):
    """检查表是否存在"""
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = %s
            );
        """, [table_name])
        return cursor.fetchone()[0]

def create_wagtail_userprofile_table():
    """手动创建wagtailusers_userprofile表"""
    with connection.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wagtailusers_userprofile (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL UNIQUE,
                preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
                current_time_zone VARCHAR(40) NOT NULL DEFAULT 'UTC',
                keyboard_shortcuts BOOLEAN NOT NULL DEFAULT false,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)
        print("✅ 创建了 wagtailusers_userprofile 表")

def main():
    print("确保Wagtail CMS表存在...")
    
    try:
        # 检查关键表是否存在
        if not check_table_exists('wagtailusers_userprofile'):
            print("❌ wagtailusers_userprofile 表不存在，尝试创建...")
            create_wagtail_userprofile_table()
        else:
            print("✅ wagtailusers_userprofile 表已存在")
        
        # 运行所有迁移
        print("执行数据库迁移...")
        call_command('migrate', verbosity=1, interactive=False)
        
        # 再次检查
        if check_table_exists('wagtailusers_userprofile'):
            print("✅ Wagtail CMS表检查完成")
            return True
        else:
            print("❌ wagtailusers_userprofile 表仍然不存在")
            return False
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
