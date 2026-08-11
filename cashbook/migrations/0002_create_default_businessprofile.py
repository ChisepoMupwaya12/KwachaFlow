from django.db import migrations


def create_default_businessprofile(apps, schema_editor):
    BusinessProfile = apps.get_model('cashbook', 'BusinessProfile')
    if not BusinessProfile.objects.exists():
        BusinessProfile.objects.create(
            name='KwachaFlow',
            owner_name='',
            phone='',
            location='',
            currency='K',
            tax_rate=0,
            opening_cash=0,
        )


def remove_default_businessprofile(apps, schema_editor):
    BusinessProfile = apps.get_model('cashbook', 'BusinessProfile')
    BusinessProfile.objects.filter(name='KwachaFlow', currency='K').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('cashbook', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_default_businessprofile, remove_default_businessprofile),
    ]
