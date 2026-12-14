from django.db import migrations


def seed_crop_calendar(apps, schema_editor):
    from agriculture.calendar_data import STARTER_CALENDAR
    Crop = apps.get_model('agriculture', 'Crop')
    Entry = apps.get_model('agriculture', 'CropCalendarEntry')
    for crop_name, activity, start, end, notes in STARTER_CALENDAR:
        crop = Crop.objects.filter(name=crop_name).first()
        if crop:
            Entry.objects.get_or_create(
                crop=crop, activity=activity, language='en',
                defaults={'start_month': start, 'end_month': end, 'notes': notes},
            )


class Migration(migrations.Migration):
    dependencies = [('agriculture', '0001_initial')]
    operations = [migrations.RunPython(seed_crop_calendar, migrations.RunPython.noop)]
