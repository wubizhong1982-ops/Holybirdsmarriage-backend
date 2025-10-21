#!/usr/bin/env python3
"""
简单的迁移清理脚本 - 不依赖Django设置
分析并清理不需要的迁移文件
"""

import os
import sys
from pathlib import Path
import shutil
from datetime import datetime

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

def get_migration_files():
    """获取所有迁移文件"""
    migration_files = {}
    
    apps = ['business', 'users', 'pages', 'contrib/sites']
    
    for app in apps:
        app_path = BASE_DIR / 'holy_marriage_backend' / app / 'migrations'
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
    total_files = 0
    for app, files in migration_files.items():
        print(f"\n📁 {app}:")
        for file in files:
            print(f"  - {file.name}")
            total_files += 1
    
    print(f"\n📊 总计: {total_files} 个迁移文件")
    return migration_files

def identify_redundant_migrations(migration_files):
    """识别冗余的迁移"""
    print("\n🔍 识别冗余迁移...")
    
    redundant_migrations = []
    
    # 分析每个应用的迁移
    for app, files in migration_files.items():
        print(f"\n📁 分析 {app} 的迁移:")
        
        for file in files:
            if file.name.startswith('0001_initial'):
                print(f"    - {file.name}: 初始迁移，建议保留")
            elif 'auto_' in file.name:
                print(f"    - {file.name}: 自动生成的迁移，可以删除")
                redundant_migrations.append(file)
            elif 'alter_' in file.name:
                print(f"    - {file.name}: 修改迁移，需要检查")
                # 对于已同步的数据库，这些修改可能已经应用
                redundant_migrations.append(file)
            else:
                print(f"    - {file.name}: 其他迁移，需要手动检查")
    
    return redundant_migrations

def create_migration_backup():
    """创建迁移文件备份"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BASE_DIR / "database" / f"migrations_backup_{timestamp}"
    
    print(f"\n📦 创建迁移文件备份: {backup_dir}")
    
    migration_files = get_migration_files()
    
    for app, files in migration_files.items():
        app_backup_dir = backup_dir / app.replace('/', '_')
        app_backup_dir.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            backup_file = app_backup_dir / file.name
            shutil.copy2(file, backup_file)
            print(f"  📁 备份: {file.name} -> {backup_file}")
    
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
        print(f"💡 要实际删除，请运行: python database/simple_migration_cleanup.py --execute")

def create_optimized_migration_script():
    """创建优化的迁移脚本"""
    script_content = '''#!/usr/bin/env python3
"""
优化的迁移脚本 - 只运行必要的迁移
由于数据库已经通过直接同步更新，大部分迁移可以跳过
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
    
    parser = argparse.ArgumentParser(description='简单迁移清理工具')
    parser.add_argument('--execute', action='store_true', help='实际执行清理（默认只是模拟）')
    parser.add_argument('--backup', action='store_true', help='创建迁移文件备份')
    
    args = parser.parse_args()
    
    print("🧹 简单迁移清理工具")
    print("=" * 60)
    
    # 分析迁移文件
    migration_files = analyze_migrations()
    
    # 识别冗余迁移
    redundant_migrations = identify_redundant_migrations(migration_files)
    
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
    print("2. 创建备份: python database/simple_migration_cleanup.py --backup")
    print("3. 执行清理: python database/simple_migration_cleanup.py --execute")
    print("4. 使用优化迁移脚本: python database/run_optimized_migrations.py")
    
    print("\n⚠️  重要提醒:")
    print("- 数据库已经通过直接同步更新，大部分迁移可以跳过")
    print("- 建议只保留初始迁移文件 (0001_initial.py)")
    print("- 删除自动生成的迁移文件 (auto_*.py)")
    print("- 删除修改迁移文件 (alter_*.py)，因为修改已经应用到数据库")

if __name__ == "__main__":
    main()
