from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("cashbook", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="businessprofile",
            name="currency",
            field=models.CharField(default="K", max_length=8),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="businessprofile",
            name="tax_rate",
            field=models.DecimalField(default=0, max_digits=5, decimal_places=2),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="moneyrecord",
            name="category",
            field=models.CharField(blank=True, default="", max_length=100),
            preserve_default=False,
        ),
    ]
