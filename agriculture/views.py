from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.translation import gettext as _
from .calendar_data import STARTER_CALENDAR, month_is_active, months_label
from .exports import csv_zip_bytes, pdf_bytes, download_filename
from .models import Crop, CropRecord, LivestockRecord, ExpenseIncome, DiaryNote, HarvestStock, DiseaseEvent, CropCalendarEntry
from .forms import CropRecordForm, LivestockRecordForm, ExpenseIncomeForm, DiaryNoteForm, HarvestStockForm, DiseaseEventForm
from .weather_service import fetch_weather, farming_tips, parse_coordinates, WeatherUnavailable, DEFAULT_LOCATION_NAME
from subscriptions.decorators import require_feature

# kind -> (form class, model, human label) for every editable record type.
RECORD_KINDS = {
    'crop': (CropRecordForm, CropRecord, _('Crop record')),
    'animal': (LivestockRecordForm, LivestockRecord, _('Livestock record')),
    'finance': (ExpenseIncomeForm, ExpenseIncome, _('Expense / income')),
    'harvest': (HarvestStockForm, HarvestStock, _('Harvest stock')),
    'disease': (DiseaseEventForm, DiseaseEvent, _('Disease / pest event')),
    'note': (DiaryNoteForm, DiaryNote, _('Diary note')),
}


def _record_kind(kind):
    try:
        return RECORD_KINDS[kind]
    except KeyError:
        raise Http404(_('Unknown record type.'))


@login_required
@require_feature('records')
def records(request):
    finance = ExpenseIncome.objects.filter(user=request.user)
    totals = finance.values('kind').annotate(total=Sum('amount_mwk'))
    total_by_kind = {row['kind']: row['total'] for row in totals}
    return render(request, 'agriculture/records.html', {
        'crops': CropRecord.objects.filter(user=request.user).select_related('crop'),
        'animals': LivestockRecord.objects.filter(user=request.user).select_related('species'),
        'finance': finance.order_by('-transaction_date', '-created_at'),
        'harvests': HarvestStock.objects.filter(user=request.user).select_related('crop'),
        'diseases': DiseaseEvent.objects.filter(user=request.user),
        'notes': DiaryNote.objects.filter(user=request.user),
        'total_income': total_by_kind.get('income', 0),
        'total_expense': total_by_kind.get('expense', 0),
    })


@login_required
@require_feature('records')
def add_record(request, kind):
    form_class, _model, kind_label = _record_kind(kind)
    form = form_class(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False); obj.user = request.user; obj.save()
        messages.success(request, _('Farm record saved.'))
        return redirect('agriculture:records')
    return render(request, 'agriculture/form.html', {'form': form, 'kind': kind, 'kind_label': kind_label, 'editing': False})


@login_required
@require_feature('records')
def edit_record(request, kind, pk):
    form_class, model, kind_label = _record_kind(kind)
    # Ownership is enforced here: another farmer's record is a 404, never editable.
    obj = get_object_or_404(model, pk=pk, user=request.user)
    form = form_class(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, _('Farm record updated.'))
        return redirect('agriculture:records')
    return render(request, 'agriculture/form.html', {'form': form, 'kind': kind, 'kind_label': kind_label, 'editing': True, 'record': obj})


@login_required
@require_feature('records')
def download_records_csv(request):
    response = HttpResponse(csv_zip_bytes(request.user), content_type='application/zip')
    response['Content-Disposition'] = f'attachment; filename="{download_filename(request.user, "zip")}"'
    return response


@login_required
@require_feature('records')
def download_records_pdf(request):
    response = HttpResponse(pdf_bytes(request.user), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{download_filename(request.user, "pdf")}"'
    return response


@login_required
@require_feature('weather')
def weather(request):
    latitude, longitude, source = parse_coordinates(request.GET)
    wants_json = request.GET.get('format') == 'json' or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    try:
        weather_data = fetch_weather(latitude, longitude)
    except WeatherUnavailable:
        if wants_json:
            return JsonResponse({'error': str(_('Weather is unavailable right now. Please check your connection and try again.'))}, status=502)
        context = {
            'latitude': latitude, 'longitude': longitude, 'location_source': source,
            'default_location_name': DEFAULT_LOCATION_NAME, 'weather': None, 'tips': [], 'weather_error': _(
                'Weather is unavailable right now. Please check your connection and try again.'),
        }
        return render(request, 'agriculture/weather.html', context)
    tips = farming_tips(weather_data)
    if wants_json:
        # Used by geolocation.js to refresh weather in place the moment
        # the device location permission is granted — no manual reload.
        return JsonResponse({
            'latitude': latitude, 'longitude': longitude, 'location_source': source,
            'current': weather_data['current'], 'daily': weather_data['daily'], 'tips': tips,
        })
    context = {
        'latitude': latitude,
        'longitude': longitude,
        'location_source': source,
        'default_location_name': DEFAULT_LOCATION_NAME,
        'weather': weather_data,
        'tips': tips,
        'weather_error': None,
    }
    return render(request, 'agriculture/weather.html', context)


@login_required
@require_feature('calendar')
def crop_calendar(request):
    from django.utils.translation import get_language
    from .season import calendar_rows
    today = timezone.localdate()
    rows, using_starter = calendar_rows(today.month, (get_language() or 'en')[:2])
    return render(request, 'agriculture/calendar.html', {
        'rows': rows,
        'active_rows': [row for row in rows if row['active']],
        'current_month_name': today.strftime('%B'),
        'using_starter': using_starter,
    })


def catalogue(request):
    return render(request, 'agriculture/catalogue.html', {'crops': Crop.objects.all(), 'animals': __import__('agriculture.models', fromlist=['AnimalSpecies']).AnimalSpecies.objects.all()})
