#!/usr/bin/env python3
"""
创建员工数据和管理员账号的脚本
使用方法: python create_employee_data.py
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

from django.contrib.auth import get_user_model
from django.db import connection

User = get_user_model()

def add_is_staff_column():
    """为现有数据库添加is_staff列（如果不存在）"""
    try:
        with connection.cursor() as cursor:
            # 检查is_staff列是否存在
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='users' AND column_name='is_staff'
            """)
            
            if not cursor.fetchone():
                print("添加is_staff列到users表...")
                cursor.execute("ALTER TABLE users ADD COLUMN is_staff boolean NOT NULL DEFAULT false")
                print("is_staff列添加成功")
            else:
                print("is_staff列已存在")
                
        return True
    except Exception as e:
        print(f"添加is_staff列时出错: {e}")
        return False

def create_admin_user():
    """创建管理员用户"""
    email = "globalyy2020@gmail.com"
    password = "admin123"
    name = "Admin User"
    
    try:
        # 检查用户是否已存在
        if User.objects.filter(email=email).exists():
            print(f"用户 {email} 已存在，正在更新...")
            user = User.objects.get(email=email)
            user.set_password(password)
            user.is_superuser = True
            user.is_staff = True
            user.is_active = True
            user.is_admin_approved = True
            user.name = name
            user.save()
            print(f"用户 {email} 已更新为管理员")
        else:
            # 创建新用户
            user = User.objects.create_superuser(
                email=email,
                password=password,
                name=name
            )
            # 设置管理员批准状态
            user.is_admin_approved = True
            user.save()
            print(f"管理员用户 {email} 创建成功")
        
        # 验证用户创建
        user = User.objects.get(email=email)
        print(f"用户信息:")
        print(f"  ID: {user.id}")
        print(f"  Email: {user.email}")
        print(f"  Name: {user.name}")
        print(f"  Is Superuser: {user.is_superuser}")
        print(f"  Is Staff: {user.is_staff}")
        print(f"  Is Active: {user.is_active}")
        print(f"  Date Joined: {user.date_joined}")
        
        return True
        
    except Exception as e:
        print(f"创建管理员用户时出错: {e}")
        return False

def create_staff_users():
    """创建普通员工用户"""
    staff_users = [
        {
            "email": "staff1@holybird.com",
            "password": "staff123",
            "name": "Staff User 1"
        },
        {
            "email": "staff2@holybird.com", 
            "password": "staff123",
            "name": "Staff User 2"
        }
    ]
    
    created_count = 0
    for staff_data in staff_users:
        try:
            if not User.objects.filter(email=staff_data["email"]).exists():
                user = User.objects.create_user(
                    email=staff_data["email"],
                    password=staff_data["password"],
                    name=staff_data["name"],
                    is_staff=True,
                    is_superuser=False
                )
                print(f"员工用户 {staff_data['email']} 创建成功")
                created_count += 1
            else:
                print(f"员工用户 {staff_data['email']} 已存在")
        except Exception as e:
            print(f"创建员工用户 {staff_data['email']} 时出错: {e}")
    
    return created_count

if __name__ == "__main__":
    print("开始创建员工数据和管理员账号...")
    
    # 首先确保数据库有is_staff列
    if add_is_staff_column():
        # 创建管理员用户
        if create_admin_user():
            print("\n✅ 管理员账号创建/更新成功!")
            
            # 创建普通员工用户
            staff_count = create_staff_users()
            print(f"✅ 创建了 {staff_count} 个员工用户")
            
            print("\n现在可以使用以下信息登录Django Admin:")
            print("  管理员用户名: globalyy2020@gmail.com")
            print("  管理员密码: admin123")
            print("\n员工用户:")
            print("  staff1@holybird.com / staff123")
            print("  staff2@holybird.com / staff123")
        else:
            print("\n❌ 管理员账号创建失败")
            sys.exit(1)
    else:
        print("\n❌ 数据库结构更新失败")
        sys.exit(1)
