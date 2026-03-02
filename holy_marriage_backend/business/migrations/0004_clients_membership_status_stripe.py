# 为 clients 表增加会员/展示/Stripe 相关列（表为 managed=False，用 RunSQL）

from django.db import migrations


def add_columns(apps, schema_editor):
    # PostgreSQL: 为 clients 表添加新列（每列单独 ALTER）
    for sql in [
        "ALTER TABLE clients ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'active';",
        "ALTER TABLE clients ADD COLUMN IF NOT EXISTS pinned_until TIMESTAMP WITH TIME ZONE NULL;",
        "ALTER TABLE clients ADD COLUMN IF NOT EXISTS membership_expires_at TIMESTAMP WITH TIME ZONE NULL;",
        "ALTER TABLE clients ADD COLUMN IF NOT EXISTS stripe_customer_id VARCHAR(255) NULL;",
        "ALTER TABLE clients ADD COLUMN IF NOT EXISTS stripe_subscription_id VARCHAR(255) NULL;",
    ]:
        schema_editor.execute(sql)


def remove_columns(apps, schema_editor):
    for col in ['status', 'pinned_until', 'membership_expires_at', 'stripe_customer_id', 'stripe_subscription_id']:
        schema_editor.execute(f"ALTER TABLE clients DROP COLUMN IF EXISTS {col};")


class Migration(migrations.Migration):

    dependencies = [
        ('business', '0003_employees_remove_activityrevision_activity_and_more'),
    ]

    operations = [
        migrations.RunPython(add_columns, remove_columns),
    ]
