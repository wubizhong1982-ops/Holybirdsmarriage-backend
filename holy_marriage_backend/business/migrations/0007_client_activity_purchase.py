# Generated manually for activity ticket purchases

import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("business", "0006_expectation_weight_0_to_5_default_0"),
    ]

    operations = [
        migrations.CreateModel(
            name="ClientActivityPurchase",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("activity_id", models.CharField(db_index=True, max_length=100)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "pending"),
                            ("paid", "paid"),
                            ("failed", "failed"),
                            ("refunded", "refunded"),
                        ],
                        default="pending",
                        max_length=20,
                    ),
                ),
                ("amount", models.DecimalField(decimal_places=2, max_digits=10)),
                ("currency", models.CharField(default="usd", max_length=10)),
                (
                    "stripe_checkout_session_id",
                    models.CharField(
                        blank=True, max_length=255, null=True, unique=True
                    ),
                ),
                (
                    "stripe_payment_intent_id",
                    models.CharField(blank=True, max_length=255, null=True),
                ),
                (
                    "ticket_token",
                    models.CharField(blank=True, max_length=64, null=True, unique=True),
                ),
                ("paid_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "client",
                    models.ForeignKey(
                        db_column="client_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="activity_purchases",
                        to="business.Clients",
                    ),
                ),
            ],
            options={
                "db_table": "client_activity_purchases",
            },
        ),
        migrations.AddIndex(
            model_name="clientactivitypurchase",
            index=models.Index(
                fields=["client_id", "activity_id"],
                name="idx_cap_client_activity",
            ),
        ),
        migrations.AddConstraint(
            model_name="clientactivitypurchase",
            constraint=models.UniqueConstraint(
                condition=models.Q(status="paid"),
                fields=("client", "activity_id"),
                name="uq_cap_one_paid_per_client_activity",
            ),
        ),
    ]
