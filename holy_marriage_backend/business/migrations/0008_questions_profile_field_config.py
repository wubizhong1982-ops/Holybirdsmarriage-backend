# 为注册问卷「年收入」「年龄」等题目写入 config.profile_field，供保存答案时同步 client_profiles

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("business", "0007_client_activity_purchase"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            UPDATE questions
            SET config = COALESCE(config, '{}'::jsonb) || '{"profile_field": "income"}'::jsonb,
                updated_at = NOW()
            WHERE id = '5fdab1e9-61fa-458a-8c86-85dd1a6bf77d'::uuid;

            UPDATE questions
            SET config = COALESCE(config, '{}'::jsonb) || '{"profile_field": "age"}'::jsonb,
                updated_at = NOW()
            WHERE id = '557b1ed7-5061-4778-9edf-71eebc4de53d'::uuid;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
