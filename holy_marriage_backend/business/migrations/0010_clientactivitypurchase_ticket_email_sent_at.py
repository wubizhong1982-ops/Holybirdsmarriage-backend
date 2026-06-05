from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("business", "0009_clients_photos_public"),
    ]

    operations = [
        migrations.AddField(
            model_name="clientactivitypurchase",
            name="ticket_email_sent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
