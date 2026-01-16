"""
创建测试 Client 数据并设置头像
使用之前上传的 test.jpg 作为所有测试 Client 的头像
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import connection
import uuid
import hashlib
import json
from wagtail.models import Collection
from holy_marriage_backend.images.models import CustomImage


class Command(BaseCommand):
    help = '创建5个测试 Client 并设置头像（使用 test.jpg）'

    def handle(self, *args, **options):
        # 步骤1：获取 test.jpg 图片（从 Client Images collection）
        try:
            client_collection = Collection.objects.get(name='Client Images')
            # 查找标题包含 "test" 或 "Test" 的图片
            test_image = CustomImage.objects.filter(
                collection=client_collection,
                title__icontains='test'
            ).first()
            
            if not test_image:
                # 如果没有找到，使用 collection 中的第一张图片
                test_image = CustomImage.objects.filter(
                    collection=client_collection
                ).first()
            
            if not test_image:
                self.stdout.write(
                    self.style.ERROR('❌ 错误：找不到 Client Images collection 中的图片')
                )
                self.stdout.write('   请先运行: uv run python holy_marriage_backend/images/upload_test_image.py')
                return
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ 找到测试图片: ID={test_image.id}, Title={test_image.title}')
            )
        except Collection.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('❌ 错误：找不到 Client Images collection')
            )
            self.stdout.write('   请先运行 SQL 脚本创建 Client Images collection')
            return
        
        # 步骤2：创建5个测试 Client 及其 Profile 数据
        # 三个在加拿大，两个在中国
        test_clients = [
            {
                'first_name': 'Test',
                'last_name': 'Client1',
                'email': 'test1@example.com',
                'phone': '13800000001',
                'profile': {
                    'gender': 'male',
                    'age': 25,
                    'country': 'Canada',
                    'postal_code': 'M5H 2N2',
                    'income': 60000.00,
                    'other_info': {'hobby': 'reading', 'city': 'Toronto'}
                }
            },
            {
                'first_name': 'Test',
                'last_name': 'Client2',
                'email': 'test2@example.com',
                'phone': '13800000002',
                'profile': {
                    'gender': 'female',
                    'age': 28,
                    'country': 'Canada',
                    'postal_code': 'H3A 0G4',
                    'income': 65000.00,
                    'other_info': {'hobby': 'traveling', 'city': 'Montreal'}
                }
            },
            {
                'first_name': 'Test',
                'last_name': 'Client3',
                'email': 'test3@example.com',
                'phone': '13800000003',
                'profile': {
                    'gender': 'male',
                    'age': 32,
                    'country': 'Canada',
                    'postal_code': 'V6B 1A1',
                    'income': 70000.00,
                    'other_info': {'hobby': 'sports', 'city': 'Vancouver'}
                }
            },
            {
                'first_name': 'Test',
                'last_name': 'Client4',
                'email': 'test4@example.com',
                'phone': '13800000004',
                'profile': {
                    'gender': 'female',
                    'age': 26,
                    'country': 'China',
                    'postal_code': '100000',
                    'income': 80000.00,
                    'other_info': {'hobby': 'music', 'city': 'Beijing'}
                }
            },
            {
                'first_name': 'Test',
                'last_name': 'Client5',
                'email': 'test5@example.com',
                'phone': '13800000005',
                'profile': {
                    'gender': 'male',
                    'age': 30,
                    'country': 'China',
                    'postal_code': '200000',
                    'income': 85000.00,
                    'other_info': {'hobby': 'photography', 'city': 'Shanghai'}
                }
            },
        ]
        
        # 使用原始 SQL 插入（因为 managed=False）
        with connection.cursor() as cursor:
            created_count = 0
            profile_count = 0
            now = timezone.now()
            
            for client_data in test_clients:
                client_id = uuid.uuid4()
                # 生成简单的密码哈希（实际应用中应该使用更安全的方法）
                password_hash = hashlib.sha256(
                    f"{client_data.get('first_name', '')}_{client_data.get('last_name', '')}_password".encode()
                ).hexdigest()
                
                # 检查是否已存在
                cursor.execute(
                    "SELECT id FROM clients WHERE email = %s",
                    [client_data['email']]
                )
                existing_client = cursor.fetchone()
                if existing_client:
                    existing_client_id = existing_client[0]
                    # 检查是否已有 ClientProfile，并更新或创建
                    profile_data = client_data.get('profile', {})
                    cursor.execute(
                        "SELECT client_id FROM client_profiles WHERE client_id = %s",
                        [existing_client_id]
                    )
                    if cursor.fetchone():
                        # Client 存在且有 Profile，更新 Profile
                        cursor.execute("""
                            UPDATE client_profiles SET
                                gender = %s,
                                age = %s,
                                country = %s,
                                postal_code = %s,
                                income = %s,
                                other_info = %s
                            WHERE client_id = %s
                        """, [
                            profile_data.get('gender'),
                            profile_data.get('age'),
                            profile_data.get('country'),
                            profile_data.get('postal_code'),
                            profile_data.get('income'),
                            json.dumps(profile_data.get('other_info')) if profile_data.get('other_info') else None,
                            existing_client_id,
                        ])
                        profile_count += 1
                        client_name = f"{client_data.get('first_name', '')} {client_data.get('last_name', '')}".strip() or client_data.get('email', 'Unknown')
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'✅ 更新已存在的 ClientProfile: {client_name}'
                            )
                        )
                        self.stdout.write(
                            f'   └─ Profile: {profile_data.get("gender", "N/A")}, {profile_data.get("age", "N/A")}岁, {profile_data.get("country", "N/A")}'
                        )
                    else:
                        # Client 存在但没有 Profile，创建 Profile
                        cursor.execute("""
                            INSERT INTO client_profiles (
                                client_id, gender, age, country, postal_code, 
                                income, other_info, created_at
                            ) VALUES (
                                %s, %s, %s, %s, %s, %s, %s, %s
                            )
                        """, [
                            existing_client_id,
                            profile_data.get('gender'),
                            profile_data.get('age'),
                            profile_data.get('country'),
                            profile_data.get('postal_code'),
                            profile_data.get('income'),
                            json.dumps(profile_data.get('other_info')) if profile_data.get('other_info') else None,
                            now,
                        ])
                        profile_count += 1
                        client_name = f"{client_data.get('first_name', '')} {client_data.get('last_name', '')}".strip() or client_data.get('email', 'Unknown')
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'✅ 为已存在的 Client 创建 ClientProfile: {client_name}'
                            )
                        )
                        self.stdout.write(
                            f'   └─ Profile: {profile_data.get("gender", "N/A")}, {profile_data.get("age", "N/A")}岁, {profile_data.get("country", "N/A")}'
                        )
                    continue
                
                # 插入 Client
                cursor.execute("""
                    INSERT INTO clients (
                        id, first_name, last_name, password_hash, phone, email, 
                        is_verified, avatar_id, created_at, updated_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                    )
                """, [
                    client_id,
                    client_data.get('first_name'),
                    client_data.get('last_name'),
                    password_hash,
                    client_data['phone'],
                    client_data['email'],
                    True,  # is_verified
                    test_image.id,  # avatar_id
                    now,
                    now,
                ])
                
                # 插入 ClientProfile
                profile_data = client_data.get('profile', {})
                cursor.execute("""
                    INSERT INTO client_profiles (
                        client_id, gender, age, country, postal_code, 
                        income, other_info, created_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s
                    )
                """, [
                    client_id,
                    profile_data.get('gender'),
                    profile_data.get('age'),
                    profile_data.get('country'),
                    profile_data.get('postal_code'),
                    profile_data.get('income'),
                    json.dumps(profile_data.get('other_info')) if profile_data.get('other_info') else None,
                    now,
                ])
                
                created_count += 1
                profile_count += 1
                client_name = f"{client_data.get('first_name', '')} {client_data.get('last_name', '')}".strip() or client_data.get('email', 'Unknown')
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ 创建 Client: {client_name} (ID: {client_id})'
                    )
                )
                self.stdout.write(
                    f'   └─ 创建 ClientProfile: {profile_data.get("gender", "N/A")}, {profile_data.get("age", "N/A")}岁, {profile_data.get("country", "N/A")}'
                )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✅ 完成！'
                )
            )
            if created_count > 0:
                self.stdout.write(
                    f'   - 创建了 {created_count} 个新的测试 Client'
                )
            if profile_count > 0:
                self.stdout.write(
                    f'   - 创建了 {profile_count} 个 ClientProfile'
                )
            self.stdout.write(
                f'   - 所有 Client 的头像都设置为: {test_image.title} (ID: {test_image.id})'
            )

