# 新建 client_expectation_criteria_weights 表（用户期望条件权重 1-5，最多 5 条）

from django.db import migrations


CREATE_SQL = """
CREATE TABLE IF NOT EXISTS client_expectation_criteria_weights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    expectation_reference_id UUID NOT NULL REFERENCES expectation_question_references(id) ON DELETE CASCADE,
    weight INTEGER NOT NULL CHECK (weight >= 1 AND weight <= 5),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    UNIQUE (client_id, expectation_reference_id)
);
CREATE INDEX IF NOT EXISTS idx_client_exp_weights_client ON client_expectation_criteria_weights(client_id);
"""

DROP_SQL = """
DROP TABLE IF EXISTS client_expectation_criteria_weights;
"""


def forward(apps, schema_editor):
    schema_editor.execute(CREATE_SQL)


def reverse(apps, schema_editor):
    schema_editor.execute(DROP_SQL)


class Migration(migrations.Migration):

    dependencies = [
        ('business', '0004_clients_membership_status_stripe'),
    ]

    operations = [
        migrations.RunPython(forward, reverse),
    ]
