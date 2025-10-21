#!/usr/bin/env python3
"""
迁移清理脚本 - 清理不需要的迁移文件
由于数据库已经通过直接同步更新，很多迁移可以跳过
"""

import os
import sys
import django
from pathlib import Path
import shutil
from datetime import datetime

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.core.management import call_command
from django.db import connection

def get_migration_files():
    """获取所有迁移文件"""
    migration_files = {}
    
    apps = ['business', 'users', 'pages', 'contrib.sites']
    
    for app in apps:
        app_path = BASE_DIR / 'holy_marriage_backend' / app.replace('.', '/') / 'migrations'
        if app_path.exists():
            files = list(app_path.glob('*.py'))
            # 排除 __init__.py
            files = [f for f in files if f.name != '__init__.py']
            migration_files[app] = sorted(files)
    
    return migration_files

def analyze_migrations():
    """分析迁移文件"""
    print("🔍 分析迁移文件...")
    
    migration_files = get_migration_files()
    
    print("\n📋 当前迁移文件:")
    for app, files in migration_files.items():
        print(f"\n📁 {app}:")
        for file in files:
            print(f"  - {file.name}")
    
    return migration_files

def check_database_tables():
    """检查数据库中的表"""
    print("\n🔍 检查数据库表...")
    
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name;
        """)
        tables = [row[0] for row in cursor.fetchall()]
    
    print(f"📊 数据库中共有 {len(tables)} 个表")
    
    # 按应用分组显示表
    app_tables = {
        'business': [t for t in tables if t.startswith('business_') or t in ['activities', 'employees', 'payments']],
        'users': [t for t in tables if t.startswith('users_') or t.startswith('auth_')],
        'pages': [t for t in tables if t.startswith('pages_') or t.startswith('wagtail')],
        'sites': [t for t in tables if t.startswith('django_site')]
    }
    
    for app, app_table_list in app_tables.items():
        if app_table_list:
            print(f"\n📁 {app} 相关表:")
            for table in app_table_list:
                print(f"  - {table}")
    
    return tables

def identify_redundant_migrations(migration_files, tables):
    """识别冗余的迁移"""
    print("\n🔍 识别冗余迁移...")
    
    redundant_migrations = []
    
    # 分析每个应用的迁移
    for app, files in migration_files.items():
        print(f"\n📁 分析 {app} 的迁移:")
        
        # 检查是否有对应的表存在
        app_has_tables = False
        if app == 'business':
            app_has_tables = any(t.startswith('business_') or t in ['activities', 'employees', 'payments'] for t in tables)
        elif app == 'users':
            app_has_tables = any(t.startswith('users_') or t.startswith('auth_') for t in tables)
        elif app == 'pages':
            app_has_tables = any(t.startswith('pages_') or t.startswith('wagtail') for t in tables)
        elif app == 'contrib.sites':
            app_has_tables = any(t.startswith('django_site') for t in tables)
        
        if app_has_tables:
            print(f"  ✅ {app} 有对应的表，迁移可能需要保留")
            
            # 检查迁移文件内容，识别可以跳过的
            for file in files:
                if file.name.startswith('0001_initial'):
                    print(f"    - {file.name}: 初始迁移，可能需要保留")
                elif 'auto_' in file.name:
                    print(f"    - {file.name}: 自动生成的迁移，可能可以删除")
                    redundant_migrations.append(file)
                elif 'alter_' in file.name:
                    print(f"    - {file.name}: 修改迁移，需要检查是否已应用")
                else:
                    print(f"    - {file.name}: 其他迁移，需要手动检查")
        else:
            print(f"  ❌ {app} 没有对应的表，所有迁移都可以删除")
            redundant_migrations.extend(files)
    
    return redundant_migrations

def create_migration_backup():
    """创建迁移文件备份"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BASE_DIR / "database" / f"migrations_backup_{timestamp}"
    
    print(f"\n📦 创建迁移文件备份: {backup_dir}")
    
    migration_files = get_migration_files()
    
    for app, files in migration_files.items():
        app_backup_dir = backup_dir / app.replace('.', '/')
        app_backup_dir.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            backup_file = app_backup_dir / file.name
            shutil.copy2(file, backup_file)
            print(f"  📁 备份: {file} -> {backup_file}")
    
    return backup_dir

def cleanup_migrations(redundant_migrations, dry_run=True):
    """清理冗余迁移"""
    if dry_run:
        print(f"\n🔍 模拟清理 {len(redundant_migrations)} 个冗余迁移文件:")
    else:
        print(f"\n🗑️  清理 {len(redundant_migrations)} 个冗余迁移文件:")
    
    for file in redundant_migrations:
        if dry_run:
            print(f"  [模拟] 将删除: {file}")
        else:
            try:
                file.unlink()
                print(f"  ✅ 已删除: {file}")
            except Exception as e:
                print(f"  ❌ 删除失败: {file} - {e}")
    
    if dry_run:
        print(f"\n💡 这是模拟运行，没有实际删除文件")
        print(f"💡 要实际删除，请运行: python database/cleanup_migrations.py --execute")

def create_optimized_migration_script():
    """创建优化的迁移脚本"""
    script_content = '''#!/usr/bin/env python3
"""
优化的迁移脚本 - 只运行必要的迁移
"""

import os
import sys
import django
from pathlib import Path

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from django.core.management import call_command

def run_essential_migrations():
    """运行必要的迁移"""
    print("🚀 运行必要的迁移...")
    
    # 只运行基础Django迁移
    essential_apps = [
        'contenttypes',
        'auth', 
        'sessions',
        'messages',
        'staticfiles',
        'admin',
        'sites'
    ]
    
    for app in essential_apps:
        try:
            print(f"迁移 {app}...")
            call_command('migrate', app, verbosity=1, interactive=False)
            print(f"✅ {app} 迁移完成")
        except Exception as e:
            print(f"❌ {app} 迁移失败: {e}")
    
    # 标记项目应用的迁移为已应用（因为数据库已经同步）
    project_apps = ['users', 'business', 'pages']
    
    for app in project_apps:
        try:
            print(f"标记 {app} 迁移为已应用...")
            call_command('migrate', app, verbosity=1, interactive=False, fake=True)
            print(f"✅ {app} 迁移标记完成")
        except Exception as e:
            print(f"❌ {app} 迁移标记失败: {e}")
    
    print("✅ 优化迁移完成!")

if __name__ == "__main__":
    run_essential_migrations()
'''
    
    script_path = BASE_DIR / "database" / "run_optimized_migrations.py"
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"\n📝 创建优化迁移脚本: {script_path}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='迁移清理工具')
    parser.add_argument('--execute', action='store_true', help='实际执行清理（默认只是模拟）')
    parser.add_argument('--backup', action='store_true', help='创建迁移文件备份')
    
    args = parser.parse_args()
    
    print("🧹 迁移清理工具")
    print("=" * 60)
    
    # 分析迁移文件
    migration_files = analyze_migrations()
    
    # 检查数据库表
    tables = check_database_tables()
    
    # 识别冗余迁移
    redundant_migrations = identify_redundant_migrations(migration_files, tables)
    
    # 创建备份
    if args.backup:
        backup_dir = create_migration_backup()
        print(f"✅ 备份完成: {backup_dir}")
    
    # 清理迁移
    cleanup_migrations(redundant_migrations, dry_run=not args.execute)
    
    # 创建优化迁移脚本
    create_optimized_migration_script()
    
    print("\n📋 建议:")
    print("1. 先运行模拟清理查看要删除的文件")
    print("2. 创建备份: python database/cleanup_migrations.py --backup")
    print("3. 执行清理: python database/cleanup_migrations.py --execute")
    print("4. 使用优化迁移脚本: python database/run_optimized_migrations.py")

if __name__ == "__main__":
    main()
