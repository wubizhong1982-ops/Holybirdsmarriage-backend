#!/usr/bin/env python
"""
创建Employee测试数据的Python脚本
每次migration后都可以重新运行此脚本来生成测试数据
"""
import os
import sys
import django
import uuid
from datetime import datetime

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.append('.')
django.setup()

from django.contrib.auth.hashers import make_password
import psycopg

def create_employee_test_data():
    """创建Employee测试数据"""
    print("🚀 开始创建Employee测试数据...")
    
    # 连接数据库
    try:
        conn = psycopg.connect(
            host='postgres',
            port=5432,
            dbname='HolyMarriage',
            user='root',
            password='password'
        )
        print("✅ 数据库连接成功")
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return
    
    # 生成密码哈希
    password_hash = make_password('admin123')
    print(f"🔐 密码哈希已生成 (密码: admin123)")
    
    # 测试数据
    employees_data = [
        {
            'email': 'admin@holybird.com',
            'name': 'System Administrator',
            'role': 'admin'
        },
        {
            'email': 'manager@holybird.com',
            'name': 'Zhang Manager',
            'role': 'admin'
        },
        {
            'email': 'staff1@holybird.com',
            'name': 'Li Staff',
            'role': 'staff'
        },
        {
            'email': 'staff2@holybird.com',
            'name': 'Wang Staff',
            'role': 'staff'
        },
        {
            'email': 'staff3@holybird.com',
            'name': 'Zhao Staff',
            'role': 'staff'
        }
    ]
    
    try:
        with conn.cursor() as cur:
            # 先删除现有的测试数据（避免重复）
            print("🗑️  清理现有测试数据...")
            test_emails = [emp['email'] for emp in employees_data]
            placeholders = ','.join(['%s'] * len(test_emails))
            cur.execute(f"DELETE FROM employees WHERE email IN ({placeholders})", test_emails)
            
            # 插入新的测试数据
            print("📝 插入新的测试数据...")
            for emp_data in employees_data:
                employee_id = str(uuid.uuid4())
                now = datetime.now()
                
                cur.execute('''
                    INSERT INTO employees (id, email, password_hash, name, role, is_active, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ''', (
                    employee_id,
                    emp_data['email'],
                    password_hash,
                    emp_data['name'],
                    emp_data['role'],
                    True,
                    now,
                    now
                ))
                print(f"  ✅ 创建员工: {emp_data['name']} ({emp_data['email']})")
            
            # 提交事务
            conn.commit()
            print("💾 数据已保存到数据库")
            
            # 验证数据
            print("\n📊 验证数据...")
            cur.execute("SELECT COUNT(*) FROM employees")
            count = cur.fetchone()[0]
            print(f"   - 总员工数: {count}")
            
            cur.execute("SELECT email, name, role FROM employees ORDER BY created_at")
            employees = cur.fetchall()
            print("   - 员工列表:")
            for emp in employees:
                print(f"     • {emp[1]} ({emp[0]}) - {emp[2]}")
                
    except Exception as e:
        print(f"❌ 创建数据时出错: {e}")
        conn.rollback()
    finally:
        conn.close()
        print("🔌 数据库连接已关闭")

def main():
    """主函数"""
    print("=" * 50)
    print("Employee测试数据生成器")
    print("=" * 50)
    
    create_employee_test_data()
    
    print("\n" + "=" * 50)
    print("✅ 完成！现在你可以:")
    print("   - 访问 http://localhost:8000/admin 查看Django Admin")
    print("   - 使用以下账户登录 (密码: admin123):")
    print("     • admin@holybird.com (管理员)")
    print("     • manager@holybird.com (管理员)")
    print("     • staff1@holybird.com (员工)")
    print("     • staff2@holybird.com (员工)")
    print("     • staff3@holybird.com (员工)")
    print("=" * 50)

if __name__ == '__main__':
    main()

