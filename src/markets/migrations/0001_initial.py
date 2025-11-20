import uuid

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Stock",
            fields=[
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("id", models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ("ticker", models.CharField(max_length=8, unique=True)),
                ("name", models.CharField(max_length=255)),
                ("exchange", models.CharField(default="NYSE", max_length=32)),
                ("sector", models.CharField(blank=True, max_length=64)),
                ("last_price", models.DecimalField(decimal_places=2, max_digits=12)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("ingested_at", models.DateTimeField(auto_now_add=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["ticker"]},
        ),
    ]
