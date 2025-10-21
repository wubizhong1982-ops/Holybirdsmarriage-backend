#!/usr/bin/env python3
"""
数据库同步脚本 - 从本地Docker同步到生产环境
使用方法：
1. 从本地Docker导出：python database/sync_database.py export
2. 在生产环境恢复：python database/sync_database.py restore <backup_file>
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

def run_command(command, description=""):
    """执行命令并返回结果"""
    print(f"🔄 {description}")
    print(f"执行命令: {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
        print(f"✅ {description} 成功")
        if result.stdout:
            print(f"输出: {result.stdout}")
        return result
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} 失败")
        print(f"错误: {e.stderr}")
        return None

def export_local_database():
    """从本地Docker导出数据库"""
    print("=" * 60)
    print("📤 从本地Docker导出数据库")
    print("=" * 60)
    
    # 生成带时间戳的备份文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"local_database_backup_{timestamp}.sql"
    backup_path = BASE_DIR / "database" / backup_file
    
    # 导出命令
    export_cmd = f"docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage > {backup_path}"
    
    result = run_command(export_cmd, f"导出数据库到 {backup_file}")
    
    if result:
        print(f"✅ 数据库已导出到: {backup_path}")
        print(f"📁 文件大小: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        # 同时导出为自定义格式（更高效）
        dump_file = f"local_database_backup_{timestamp}.dump"
        dump_path = BASE_DIR / "database" / dump_file
        
        dump_cmd = f"docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage -Fc > {dump_path}"
        dump_result = run_command(dump_cmd, f"导出数据库到 {dump_file} (自定义格式)")
        
        if dump_result:
            print(f"✅ 自定义格式备份已导出到: {dump_path}")
            print(f"📁 文件大小: {dump_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        print("\n📋 下一步操作:")
        print(f"1. 将备份文件传输到生产服务器:")
        print(f"   scp {backup_path} user@production-server:/tmp/")
        print(f"   scp {dump_path} user@production-server:/tmp/")
        print("2. 在生产服务器上运行恢复命令:")
        print(f"   python database/sync_database.py restore {backup_file}")
        
        return backup_file, dump_file
    
    return None, None

def restore_production_database(backup_file):
    """在生产环境恢复数据库"""
    print("=" * 60)
    print("📥 在生产环境恢复数据库")
    print("=" * 60)
    
    backup_path = Path(backup_file)
    if not backup_path.is_absolute():
        backup_path = BASE_DIR / "database" / backup_file
    
    if not backup_path.exists():
        print(f"❌ 备份文件不存在: {backup_path}")
        return False
    
    print(f"📁 使用备份文件: {backup_path}")
    print(f"📁 文件大小: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    # 检查文件格式
    is_dump_format = backup_file.endswith('.dump')
    
    if is_dump_format:
        # 使用 pg_restore 恢复自定义格式
        restore_cmd = f"docker exec -i holy_marriage_backend_production_postgres pg_restore -U debug -d holy_marriage_backend --clean --if-exists < {backup_path}"
        description = "恢复数据库 (自定义格式)"
    else:
        # 使用 psql 恢复SQL格式
        restore_cmd = f"docker exec -i holy_marriage_backend_production_postgres psql -U debug -d holy_marriage_backend < {backup_path}"
        description = "恢复数据库 (SQL格式)"
    
    # 确认操作
    print(f"\n⚠️  警告: 这将覆盖生产数据库的所有数据!")
    confirm = input("确认继续? (yes/no): ")
    if confirm.lower() != 'yes':
        print("❌ 操作已取消")
        return False
    
    result = run_command(restore_cmd, description)
    
    if result:
        print("✅ 数据库恢复成功")
        
        # 验证恢复结果
        print("\n🔍 验证恢复结果...")
        verify_cmd = "docker exec holy_marriage_backend_production_django python manage.py showmigrations"
        verify_result = run_command(verify_cmd, "检查迁移状态")
        
        if verify_result:
            print("✅ 数据库同步完成!")
            return True
    
    return False

def check_containers():
    """检查Docker容器状态"""
    print("🔍 检查Docker容器状态...")
    
    # 检查本地容器
    local_cmd = "docker ps --filter name=holy_marriage_backend_local_postgres --format 'table {{.Names}}\t{{.Status}}'"
    local_result = run_command(local_cmd, "检查本地PostgreSQL容器")
    
    # 检查生产容器
    prod_cmd = "docker ps --filter name=holy_marriage_backend_production_postgres --format 'table {{.Names}}\t{{.Status}}'"
    prod_result = run_command(prod_cmd, "检查生产PostgreSQL容器")
    
    return local_result is not None, prod_result is not None

def main():
    parser = argparse.ArgumentParser(description='数据库同步工具')
    parser.add_argument('action', choices=['export', 'restore'], help='操作类型: export(导出) 或 restore(恢复)')
    parser.add_argument('backup_file', nargs='?', help='恢复时指定的备份文件名')
    
    args = parser.parse_args()
    
    print("🚀 数据库同步工具")
    print("=" * 60)
    
    if args.action == 'export':
        # 检查本地容器
        local_running, _ = check_containers()
        if not local_running:
            print("❌ 本地PostgreSQL容器未运行，请先启动:")
            print("   docker-compose -f docker-compose.local.yml up -d postgres")
            return False
        
        export_local_database()
        
    elif args.action == 'restore':
        if not args.backup_file:
            print("❌ 恢复操作需要指定备份文件名")
            print("使用方法: python database/sync_database.py restore <backup_file>")
            return False
        
        # 检查生产容器
        _, prod_running = check_containers()
        if not prod_running:
            print("❌ 生产PostgreSQL容器未运行，请先启动:")
            print("   docker-compose -f docker-compose.production.yml up -d postgres")
            return False
        
        restore_production_database(args.backup_file)

if __name__ == "__main__":
    main()
