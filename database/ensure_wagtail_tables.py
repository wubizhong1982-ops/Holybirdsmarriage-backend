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

def main():
    print("确保Wagtail CMS表存在...")
    
    try:
        # 强制运行所有迁移，包括Wagtail
        print("执行数据库迁移...")
        call_command('migrate', verbosity=1, interactive=False)
        
        # 特别运行Wagtail相关的迁移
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
        
        for app in wagtail_apps:
            try:
                print(f"迁移 {app}...")
                call_command('migrate', app, verbosity=1, interactive=False)
            except Exception as e:
                print(f"警告: {app} 迁移失败: {e}")
        
        print("✅ Wagtail CMS表检查完成")
        return True
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
