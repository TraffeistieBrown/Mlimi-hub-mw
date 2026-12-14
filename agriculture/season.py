"""Shared crop-calendar row building for the calendar page and dashboard."""
from .calendar_data import STARTER_CALENDAR, month_is_active, months_label


def calendar_rows(current_month, language='en'):
    """Return calendar rows (dicts) from database entries, falling back to
    the built-in starter guide when no entries exist yet."""
    from .models import CropCalendarEntry

    entries = (CropCalendarEntry.objects.filter(language__in=[language, 'en'])
               .select_related('crop').order_by('crop__name', 'start_month'))
    rows = [{
        'crop': entry.crop.name,
        'activity': entry.activity,
        'start_month': entry.start_month,
        'end_month': entry.end_month,
        'months': months_label(entry.start_month, entry.end_month),
        'district': entry.district,
        'notes': entry.notes,
        'active': month_is_active(current_month, entry.start_month, entry.end_month),
    } for entry in entries]
    if rows:
        return rows, False
    starter = [{
        'crop': crop, 'activity': activity, 'start_month': start, 'end_month': end,
        'months': months_label(start, end), 'district': '', 'notes': notes,
        'active': month_is_active(current_month, start, end),
    } for crop, activity, start, end, notes in STARTER_CALENDAR]
    return starter, True
