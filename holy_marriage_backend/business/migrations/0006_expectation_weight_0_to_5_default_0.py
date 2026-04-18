# weight 改为 0-5，默认 0（0 表示已答题未选入权重）

from django.db import migrations


def forward(apps, schema_editor):
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "DROP CONSTRAINT IF EXISTS client_expectation_criteria_weights_weight_check;"
    )
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "ADD CONSTRAINT client_expectation_criteria_weights_weight_check "
        "CHECK (weight >= 0 AND weight <= 5);"
    )
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "ALTER COLUMN weight SET DEFAULT 0;"
    )


def reverse(apps, schema_editor):
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "DROP CONSTRAINT IF EXISTS client_expectation_criteria_weights_weight_check;"
    )
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "ADD CONSTRAINT client_expectation_criteria_weights_weight_check "
        "CHECK (weight >= 1 AND weight <= 5);"
    )
    schema_editor.execute(
        "ALTER TABLE client_expectation_criteria_weights "
        "ALTER COLUMN weight DROP DEFAULT;"
    )


class Migration(migrations.Migration):

    dependencies = [
        ('business', '0005_client_expectation_criteria_weights'),
    ]

    operations = [
        migrations.RunPython(forward, reverse),
    ]
