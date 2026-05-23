# 为 clients 表新增 photos_public 字段的「state-only」占位迁移。
#
# 背景：
#   - clients 表是 Meta.managed = False，schema 由人工 SQL 维护
#     （见 database/add_clients_photos_public.sql）。
#   - 本迁移仅在 Django 的 migration state 中登记字段，避免下次
#     `python manage.py makemigrations business` 时再自动生成。
#   - 数据库层完全不做任何 schema 变更（database_operations 为空）。

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("business", "0008_questions_profile_field_config"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name="clients",
                    name="photos_public",
                    field=models.BooleanField(
                        default=True,
                        db_column="photos_public",
                        verbose_name="照片是否公开",
                    ),
                ),
            ],
        ),
    ]
