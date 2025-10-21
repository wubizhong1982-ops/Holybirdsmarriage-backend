#!/usr/bin/env python3
"""
修复Wagtail CMS数据库表问题的脚本
使用方法: python fix_wagtail_tables.py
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

from django.db import connection
from django.core.management import call_command
from django.contrib.auth import get_user_model

User = get_user_model()

def check_wagtail_tables():
    """检查Wagtail相关表是否存在"""
    with connection.cursor() as cursor:
        # 检查关键的Wagtail表
        wagtail_tables = [
            'wagtailusers_userprofile',
            'wagtailcore_page',
            'wagtailcore_site',
            'wagtailimages_image',
            'wagtaildocs_document',
            'wagtailadmin_userprofile'
        ]
        
        missing_tables = []
        for table in wagtail_tables:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                );
            """, [table])
            
            exists = cursor.fetchone()[0]
            if not exists:
                missing_tables.append(table)
                print(f"❌ 表 {table} 不存在")
            else:
                print(f"✅ 表 {table} 存在")
        
        return missing_tables

def fix_wagtail_migrations():
    """修复Wagtail迁移问题"""
    print("开始修复Wagtail迁移...")
    
    try:
        # 强制运行所有迁移
        print("执行数据库迁移...")
        call_command('migrate', verbosity=2, interactive=False)
        
        # 检查迁移状态
        print("\n检查迁移状态...")
        call_command('showmigrations', verbosity=1)
        
        return True
    except Exception as e:
        print(f"迁移执行失败: {e}")
        return False

def create_wagtail_site():
    """创建Wagtail站点"""
    try:
        from wagtail.models import Site, Page
        from wagtail.rich_text import RichText
        
        # 检查是否已有站点
        if Site.objects.exists():
            print("✅ Wagtail站点已存在")
            return True
        
        print("创建Wagtail站点...")
        
        # 创建根页面
        root_page = Page.objects.filter(depth=1).first()
        if not root_page:
            root_page = Page.add_root(instance=Page(
                title="Root",
                slug="root",
                content_type_id=1,  # Page content type
                path="0001",
                depth=1,
                numchild=0,
                url_path="/",
                live=True,
                has_unpublished_changes=False,
                show_in_menus=False,
                locked=False,
                latest_revision_created_at=None,
                first_published_at=None,
                last_published_at=None,
                live_revision=None,
            ))
            print("✅ 创建了根页面")
        
        # 创建站点
        site = Site.objects.create(
            hostname="holy-birds-backend.onrender.com",
            port=443,
            is_default_site=True,
            root_page=root_page
        )
        print("✅ 创建了Wagtail站点")
        
        return True
        
    except Exception as e:
        print(f"创建Wagtail站点失败: {e}")
        return False

def main():
    print("开始检查和修复Wagtail CMS数据库...")
    
    # 检查表是否存在
    print("\n1. 检查Wagtail表...")
    missing_tables = check_wagtail_tables()
    
    if missing_tables:
        print(f"\n发现 {len(missing_tables)} 个缺失的表，尝试修复...")
        
        # 尝试修复迁移
        if fix_wagtail_migrations():
            print("✅ 迁移修复成功")
            
            # 再次检查表
            print("\n重新检查表...")
            missing_tables = check_wagtail_tables()
            
            if not missing_tables:
                print("✅ 所有Wagtail表已创建")
            else:
                print(f"❌ 仍有 {len(missing_tables)} 个表缺失")
                return False
        else:
            print("❌ 迁移修复失败")
            return False
    else:
        print("✅ 所有Wagtail表都存在")
    
    # 创建Wagtail站点
    print("\n2. 检查Wagtail站点...")
    if create_wagtail_site():
        print("✅ Wagtail站点配置完成")
    else:
        print("❌ Wagtail站点配置失败")
        return False
    
    print("\n✅ Wagtail CMS数据库修复完成!")
    return True

if __name__ == "__main__":
    if main():
        print("\n现在可以访问Wagtail CMS了!")
        print("访问地址: https://holy-birds-backend.onrender.com/cms/")
        sys.exit(0)
    else:
        print("\n❌ Wagtail CMS数据库修复失败")
        sys.exit(1)
