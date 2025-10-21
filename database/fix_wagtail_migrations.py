#!/usr/bin/env python3
"""
修复Wagtail迁移问题的安全脚本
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
from django.db import connection, transaction

def check_migration_status():
    """检查迁移状态"""
    print("检查迁移状态...")
    try:
        call_command('showmigrations', verbosity=1)
        return True
    except Exception as e:
        print(f"检查迁移状态失败: {e}")
        return False

def reset_wagtail_migrations():
    """重置Wagtail迁移状态"""
    print("重置Wagtail迁移状态...")
    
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
    
    # 也重置项目应用、allauth应用和Django admin应用的迁移记录
    project_apps = ['users', 'business', 'pages']
    allauth_apps = ['account', 'socialaccount', 'mfa']
    django_apps = ['admin']  # Django admin也依赖用户模型
    contrib_apps = ['sites']  # 自定义sites迁移
    third_party_apps = ['authtoken']  # rest_framework.authtoken有迁移
    
    with connection.cursor() as cursor:
        # 重置Wagtail应用
        for app in wagtail_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")
        
        # 重置项目应用
        for app in project_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")
        
        # 重置allauth应用
        for app in allauth_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")
        
        # 重置Django应用
        for app in django_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")
        
        # 重置contrib应用
        for app in contrib_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")
        
        # 重置第三方应用
        for app in third_party_apps:
            try:
                # 删除迁移记录
                cursor.execute("DELETE FROM django_migrations WHERE app = %s", [app])
                print(f"✅ 重置了 {app} 的迁移记录")
            except Exception as e:
                print(f"⚠️ 重置 {app} 迁移记录失败: {e}")

def run_wagtail_migrations():
    """运行Wagtail迁移"""
    print("运行Wagtail迁移...")
    
    try:
        # 先运行基础Django迁移
        print("迁移基础Django应用...")
        call_command('migrate', 'contenttypes', verbosity=1, interactive=False)
        call_command('migrate', 'auth', verbosity=1, interactive=False)
        call_command('migrate', 'sessions', verbosity=1, interactive=False)
        call_command('migrate', 'messages', verbosity=1, interactive=False)
        call_command('migrate', 'staticfiles', verbosity=1, interactive=False)
        print("✅ 基础Django应用迁移完成")
        
        # 运行Wagtail迁移 - 按正确的依赖顺序
        wagtail_apps = [
            'wagtailcore',        # 核心，其他都依赖它
            'wagtailadmin',       # 管理界面
            'wagtailusers',       # 用户管理
            'wagtailimages',      # 图片管理 - pages依赖它
            'wagtaildocs',        # 文档管理
            'wagtailsearch',      # 搜索功能
            'wagtailforms',       # 表单功能
            'wagtailredirects',   # 重定向
            'wagtailembeds',      # 嵌入内容
            'wagtailsites',       # 站点管理
            'wagtailsnippets',    # 代码片段
            'modelcluster',       # 模型集群
            'taggit'              # 标签系统
        ]
        
        for app in wagtail_apps:
            try:
                print(f"迁移 {app}...")
                call_command('migrate', app, verbosity=1, interactive=False)
                print(f"✅ {app} 迁移完成")
            except Exception as e:
                print(f"❌ {app} 迁移失败: {e}")
                # 继续执行其他迁移
        
        # 运行项目应用的迁移 - 确保依赖关系正确
        print("迁移 users (admin、allauth和business依赖它)...")
        call_command('migrate', 'users', verbosity=1, interactive=False)
        print("✅ users 迁移完成")
        
        # 运行Django admin迁移 (依赖users)
        print("迁移 Django admin...")
        call_command('migrate', 'admin', verbosity=1, interactive=False)
        print("✅ Django admin 迁移完成")
        
        # 运行allauth迁移 (依赖users)
        print("迁移 allauth 应用...")
        call_command('migrate', 'account', verbosity=1, interactive=False)
        call_command('migrate', 'socialaccount', verbosity=1, interactive=False)
        call_command('migrate', 'mfa', verbosity=1, interactive=False)
        print("✅ allauth 迁移完成")
        
        # 运行第三方应用迁移
        print("迁移第三方应用...")
        call_command('migrate', 'authtoken', verbosity=1, interactive=False)
        print("✅ 第三方应用迁移完成")
        
        # 运行business应用 (依赖users)
        print("迁移 business (依赖users)...")
        call_command('migrate', 'business', verbosity=1, interactive=False)
        print("✅ business 迁移完成")
        
        # 运行sites应用 (自定义迁移)
        print("迁移 sites (自定义迁移)...")
        call_command('migrate', 'sites', verbosity=1, interactive=False)
        print("✅ sites 迁移完成")
        
        # 最后运行pages迁移，因为它依赖wagtailimages
        print("迁移 pages (依赖wagtailimages)...")
        call_command('migrate', 'pages', verbosity=1, interactive=False)
        print("✅ pages 迁移完成")
        
        return True
        
    except Exception as e:
        print(f"迁移执行失败: {e}")
        return False

def verify_wagtail_tables():
    """验证Wagtail表是否存在"""
    print("验证Wagtail表...")
    
    required_tables = [
        'wagtailusers_userprofile',
        'wagtailcore_page',
        'wagtailcore_site',
        'wagtailimages_image',
        'wagtaildocs_document'
    ]
    
    with connection.cursor() as cursor:
        for table in required_tables:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                );
            """, [table])
            
            exists = cursor.fetchone()[0]
            if exists:
                print(f"✅ {table} 存在")
            else:
                print(f"❌ {table} 不存在")
                return False
    
    return True

def main():
    print("开始修复Wagtail迁移问题...")
    
    try:
        # 检查当前迁移状态
        if not check_migration_status():
            print("❌ 无法检查迁移状态")
            return False
        
        # 重置Wagtail迁移状态
        reset_wagtail_migrations()
        
        # 运行迁移
        if not run_wagtail_migrations():
            print("❌ 迁移执行失败")
            return False
        
        # 验证表是否存在
        if not verify_wagtail_tables():
            print("❌ Wagtail表验证失败")
            return False
        
        print("✅ Wagtail迁移修复完成!")
        return True
        
    except Exception as e:
        print(f"❌ 修复过程失败: {e}")
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
