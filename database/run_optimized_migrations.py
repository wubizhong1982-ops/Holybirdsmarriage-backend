#!/usr/bin/env python3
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
