import io
import json
import zipfile
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from subscriptions.models import PackageDefinition, Subscription
from .calendar_data import month_is_active
from .models import Crop, CropRecord, ExpenseIncome, DiaryNote, CropCalendarEntry


def make_complete_user(phone):
    user = get_user_model().objects.create_user(phone_number=phone, password='FarmStrong123!', full_name='Test Farmer')
    package, _ = PackageDefinition.objects.get_or_create(code='COMPLETE', defaults={'name': 'Mlimi Complete', 'monthly_scan_allowance': 30})
    Subscription.objects.create(
        user=user, package=package, status='active', duration='monthly',
        start_date=timezone.now() - timedelta(days=1), end_date=timezone.now() + timedelta(days=30),
    )
    return user


class FarmRecordEditDownloadTests(TestCase):
    def setUp(self):
        self.user = make_complete_user('+265991111111')
        self.other = make_complete_user('+265992222222')
        self.crop = Crop.objects.create(name='Maize')
        self.record = CropRecord.objects.create(user=self.user, crop=self.crop, field_name='North Field', quantity_harvested='100', unit='kg')
        self.finance = ExpenseIncome.objects.create(user=self.user, kind='expense', category='Seed', amount_mwk='5000', transaction_date='2026-01-05')
        self.note = DiaryNote.objects.create(user=self.user, title='Rain', body='Good rain today')
        self.client.force_login(self.user)

    def test_owner_can_edit_crop_record(self):
        url = reverse('agriculture:edit_record', kwargs={'kind': 'crop', 'pk': self.record.pk})
        response = self.client.post(url, {'crop': self.crop.pk, 'field_name': 'South Field', 'variety': '', 'planting_date': '', 'expected_harvest': '', 'actual_harvest': '', 'quantity_harvested': '120', 'unit': 'kg', 'notes': 'Updated'})
        self.assertRedirects(response, reverse('agriculture:records'))
        self.record.refresh_from_db()
        self.assertEqual(self.record.field_name, 'South Field')
        self.assertEqual(str(self.record.quantity_harvested), '120.00')

    def test_owner_can_edit_finance_and_note(self):
        self.client.post(reverse('agriculture:edit_record', kwargs={'kind': 'finance', 'pk': self.finance.pk}),
                         {'kind': 'income', 'category': 'Sales', 'amount_mwk': '9000', 'transaction_date': '2026-01-06', 'notes': 'Sold maize'})
        self.finance.refresh_from_db()
        self.assertEqual(self.finance.kind, 'income')
        self.client.post(reverse('agriculture:edit_record', kwargs={'kind': 'note', 'pk': self.note.pk}),
                         {'title': 'Rain updated', 'body': 'Heavy rain'})
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Rain updated')

    def test_edit_form_loads_for_owner(self):
        response = self.client.get(reverse('agriculture:edit_record', kwargs={'kind': 'crop', 'pk': self.record.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'North Field')

    def test_another_farmers_record_cannot_be_edited(self):
        self.client.force_login(self.other)
        url = reverse('agriculture:edit_record', kwargs={'kind': 'crop', 'pk': self.record.pk})
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.post(url, {'crop': self.crop.pk, 'field_name': 'Hacked'})
        self.record.refresh_from_db()
        self.assertEqual(self.record.field_name, 'North Field')

    def test_unknown_record_kind_404(self):
        response = self.client.get(reverse('agriculture:add_record', kwargs={'kind': 'spaceship'}))
        self.assertEqual(response.status_code, 404)

    def test_records_page_shows_edit_and_download_links(self):
        response = self.client.get(reverse('agriculture:records'))
        self.assertContains(response, 'Download my records')
        self.assertContains(response, reverse('agriculture:edit_record', kwargs={'kind': 'crop', 'pk': self.record.pk}))

    def test_download_csv_zip_contains_own_records_only(self):
        ExpenseIncome.objects.create(user=self.other, kind='expense', category='OtherFarmerCategory', amount_mwk='1', transaction_date='2026-01-01')
        response = self.client.get(reverse('agriculture:download_records_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/zip')
        archive = zipfile.ZipFile(io.BytesIO(response.content))
        self.assertIn('crop_records.csv', archive.namelist())
        self.assertIn('expenses_income.csv', archive.namelist())
        finance_csv = archive.read('expenses_income.csv').decode()
        self.assertIn('Seed', finance_csv)
        self.assertNotIn('OtherFarmerCategory', finance_csv)

    def test_download_pdf(self):
        response = self.client.get(reverse('agriculture:download_records_pdf'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_records_require_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('agriculture:records')).status_code, 302)


FAKE_WEATHER = {
    'current': {'temperature_2m': 27.5, 'relative_humidity_2m': 70, 'apparent_temperature': 29.0,
                'weather_code': 61, 'wind_speed_10m': 12.0, 'wind_direction_10m': 90, 'time': '2026-12-14T10:00'},
    'daily': {
        'time': ['2026-12-14', '2026-12-15'],
        'weather_code': [61, 2],
        'temperature_2m_max': [30.0, 31.0],
        'temperature_2m_min': [19.0, 20.0],
        'precipitation_probability_max': [80, 20],
        'precipitation_sum': [8.0, 0.0],
        'wind_speed_10m_max': [15.0, 10.0],
    },
    'timezone': 'Africa/Blantyre',
}


class WeatherAndCalendarTests(TestCase):
    def setUp(self):
        self.user = make_complete_user('+265993333333')
        self.client.force_login(self.user)

    def test_weather_page_uses_free_api_and_device_coordinates(self):
        with patch('agriculture.weather_service.urllib.request.urlopen') as mock_open:
            mock_response = mock_open.return_value.__enter__.return_value
            mock_response.read.return_value = json.dumps(FAKE_WEATHER).encode()
            response = self.client.get(reverse('agriculture:weather'), {'lat': '-15.7869', 'lon': '35.0059', 'source': 'device'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '27.5')
        self.assertContains(response, 'Slight rain')
        self.assertContains(response, 'Use my location')
        called_url = mock_open.call_args[0][0].full_url
        self.assertIn('api.open-meteo.com', called_url)
        self.assertIn('latitude=-15.7869', called_url)
        self.assertEqual(response.context['location_source'], 'device')

    def test_weather_defaults_to_lilongwe_without_coordinates(self):
        with patch('agriculture.weather_service.urllib.request.urlopen') as mock_open:
            mock_response = mock_open.return_value.__enter__.return_value
            mock_response.read.return_value = json.dumps(FAKE_WEATHER).encode()
            response = self.client.get(reverse('agriculture:weather'))
        self.assertEqual(response.context['location_source'], 'default')
        self.assertIn('latitude=-13.9626', mock_open.call_args[0][0].full_url)

    def test_weather_invalid_coordinates_fall_back_to_default(self):
        with patch('agriculture.weather_service.urllib.request.urlopen') as mock_open:
            mock_response = mock_open.return_value.__enter__.return_value
            mock_response.read.return_value = json.dumps(FAKE_WEATHER).encode()
            response = self.client.get(reverse('agriculture:weather'), {'lat': '999', 'lon': 'abc'})
        self.assertEqual(response.context['location_source'], 'invalid')
        self.assertIn('latitude=-13.9626', mock_open.call_args[0][0].full_url)

    def test_weather_api_failure_shows_message_not_error_page(self):
        with patch('agriculture.weather_service.urllib.request.urlopen', side_effect=OSError('down')):
            response = self.client.get(reverse('agriculture:weather'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Weather is unavailable')

    def test_month_is_active_handles_year_wrap(self):
        self.assertTrue(month_is_active(12, 11, 2))
        self.assertTrue(month_is_active(1, 11, 2))
        self.assertFalse(month_is_active(6, 11, 2))
        self.assertTrue(month_is_active(5, 5, 5))

    def test_weather_json_endpoint_for_auto_update_after_location(self):
        fake = {'current': {'temperature': 26.5, 'label': 'Partly cloudy', 'icon': 'bi-cloud-sun', 'humidity': 55, 'wind_speed': 9, 'feels_like': 27.0}, 'daily': [], 'timezone_name': 'Africa/Blantyre'}
        with patch('agriculture.views.fetch_weather', return_value=fake):
            response = self.client.get(reverse('agriculture:weather'), {'lat': '-13.9', 'lon': '33.7', 'format': 'json'})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['current']['temperature'], 26.5)
        self.assertEqual(payload['location_source'], 'device')
        self.assertIn('tips', payload)

    def test_weather_json_endpoint_errors_as_502(self):
        from .weather_service import WeatherUnavailable
        with patch('agriculture.views.fetch_weather', side_effect=WeatherUnavailable('down')):
            response = self.client.get(reverse('agriculture:weather'), {'format': 'json'})
        self.assertEqual(response.status_code, 502)
        self.assertIn('error', response.json())

    def test_crop_calendar_shows_database_entries(self):
        crop = Crop.objects.create(name='Groundnut')
        CropCalendarEntry.objects.create(crop=crop, activity='Planting', start_month=10, end_month=11, notes='Plant with rains')
        current_month = timezone.localdate().month
        CropCalendarEntry.objects.create(crop=crop, activity='This month activity', start_month=current_month, end_month=current_month)
        response = self.client.get(reverse('agriculture:crop_calendar'))
        self.assertContains(response, 'Planting')
        self.assertContains(response, 'This month activity')
        self.assertContains(response, 'In season this month')

    def test_crop_calendar_falls_back_to_starter_guide(self):
        response = self.client.get(reverse('agriculture:crop_calendar'))
        self.assertTrue(response.context['using_starter'])
        self.assertContains(response, 'Maize')
        self.assertContains(response, 'Land preparation')
