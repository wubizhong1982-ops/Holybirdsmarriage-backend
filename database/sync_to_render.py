#!/usr/bin/env python3
"""
Render数据库同步脚本
将本地Docker数据库同步到Render PostgreSQL数据库
"""

import os
import sys
import subprocess
import psycopg2
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# Render数据库连接信息
RENDER_DB_CONFIG = {
    'host': 'dpg-d3rhu7hr0fns73dlld60-a.oregon-postgres.render.com',
    'port': 5432,
    'database': 'holy_marriage_db',
    'user': 'root',
    'password': 'LFMnloJTnMZyFY50penoJB62kD0K3TYh'
}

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

def test_render_connection():
    """测试Render数据库连接"""
    print("🔍 测试Render数据库连接...")
    
    try:
        conn = psycopg2.connect(**RENDER_DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ Render数据库连接成功")
        print(f"📊 数据库版本: {version}")
        
        # 检查当前数据库状态
        cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';")
        table_count = cursor.fetchone()[0]
        print(f"📊 当前表数量: {table_count}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Render数据库连接失败: {e}")
        return False

def backup_render_database():
    """备份Render数据库"""
    print("📤 备份Render数据库...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"render_backup_{timestamp}.sql"
    backup_path = BASE_DIR / "database" / backup_file
    
    # 使用pg_dump备份Render数据库
    dump_cmd = f"pg_dump -h {RENDER_DB_CONFIG['host']} -p {RENDER_DB_CONFIG['port']} -U {RENDER_DB_CONFIG['user']} -d {RENDER_DB_CONFIG['database']} > {backup_path}"
    
    # 设置密码环境变量
    env = os.environ.copy()
    env['PGPASSWORD'] = RENDER_DB_CONFIG['password']
    
    try:
        result = subprocess.run(dump_cmd, shell=True, env=env, capture_output=True, text=True, check=True)
        print(f"✅ Render数据库备份成功: {backup_path}")
        print(f"📁 文件大小: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
        return backup_file
    except subprocess.CalledProcessError as e:
        print(f"❌ Render数据库备份失败: {e.stderr}")
        return None

def export_local_database():
    """从本地Docker导出数据库"""
    print("📤 从本地Docker导出数据库...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"local_to_render_{timestamp}.sql"
    backup_path = BASE_DIR / "database" / backup_file
    
    # 导出本地数据库
    export_cmd = f"docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage > {backup_path}"
    
    result = run_command(export_cmd, f"导出本地数据库到 {backup_file}")
    
    if result:
        print(f"✅ 本地数据库已导出: {backup_path}")
        print(f"📁 文件大小: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
        return backup_file
    
    return None

def sync_to_render(backup_file):
    """将本地数据库同步到Render"""
    print("🔄 同步数据库到Render...")
    
    backup_path = BASE_DIR / "database" / backup_file
    
    if not backup_path.exists():
        print(f"❌ 备份文件不存在: {backup_path}")
        return False
    
    print(f"📁 使用备份文件: {backup_path}")
    print(f"📁 文件大小: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    # 确认操作
    print(f"\n⚠️  警告: 这将覆盖Render数据库的所有数据!")
    print(f"目标数据库: {RENDER_DB_CONFIG['host']}:{RENDER_DB_CONFIG['port']}/{RENDER_DB_CONFIG['database']}")
    confirm = input("确认继续? (yes/no): ")
    if confirm.lower() != 'yes':
        print("❌ 操作已取消")
        return False
    
    # 使用psql恢复数据到Render
    restore_cmd = f"psql -h {RENDER_DB_CONFIG['host']} -p {RENDER_DB_CONFIG['port']} -U {RENDER_DB_CONFIG['user']} -d {RENDER_DB_CONFIG['database']} < {backup_path}"
    
    # 设置密码环境变量
    env = os.environ.copy()
    env['PGPASSWORD'] = RENDER_DB_CONFIG['password']
    
    try:
        print("🔄 正在同步数据到Render...")
        result = subprocess.run(restore_cmd, shell=True, env=env, capture_output=True, text=True, check=True)
        print("✅ 数据库同步成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 数据库同步失败: {e.stderr}")
        return False

def verify_sync():
    """验证同步结果"""
    print("🔍 验证同步结果...")
    
    try:
        conn = psycopg2.connect(**RENDER_DB_CONFIG)
        cursor = conn.cursor()
        
        # 检查表数量
        cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';")
        table_count = cursor.fetchone()[0]
        print(f"📊 Render数据库表数量: {table_count}")
        
        # 检查关键表
        key_tables = ['django_migrations', 'auth_user', 'users_user']
        for table in key_tables:
            cursor.execute(f"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table}');")
            exists = cursor.fetchone()[0]
            if exists:
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                count = cursor.fetchone()[0]
                print(f"✅ {table}: {count} 条记录")
            else:
                print(f"❌ {table}: 不存在")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False

def main():
    print("🚀 Render数据库同步工具")
    print("=" * 60)
    print(f"目标数据库: {RENDER_DB_CONFIG['host']}:{RENDER_DB_CONFIG['port']}/{RENDER_DB_CONFIG['database']}")
    print("=" * 60)
    
    # 步骤1: 测试连接
    if not test_render_connection():
        print("❌ 无法连接到Render数据库，请检查连接信息")
        return False
    
    # 步骤2: 备份Render数据库
    print("\n" + "=" * 60)
    backup_file = backup_render_database()
    if not backup_file:
        print("❌ Render数据库备份失败")
        return False
    
    # 步骤3: 导出本地数据库
    print("\n" + "=" * 60)
    local_backup = export_local_database()
    if not local_backup:
        print("❌ 本地数据库导出失败")
        return False
    
    # 步骤4: 同步到Render
    print("\n" + "=" * 60)
    if not sync_to_render(local_backup):
        print("❌ 同步失败")
        return False
    
    # 步骤5: 验证同步结果
    print("\n" + "=" * 60)
    if not verify_sync():
        print("⚠️  同步可能不完整，请手动检查")
        return False
    
    print("\n🎉 数据库同步完成!")
    print(f"📁 Render备份文件: {backup_file}")
    print(f"📁 本地备份文件: {local_backup}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n❌ 操作被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)
