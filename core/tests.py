from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from unittest.mock import patch


class LanguageSwitchTests(TestCase):
    def test_language_selector_present_on_pages(self):
        for url_name in ('core:home', 'core:about', 'marketplace:list', 'agriculture:catalogue', 'subscriptions:plans'):
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name))
                self.assertContains(response, 'Chichewa')
                self.assertContains(response, 'name="language"')
                self.assertContains(response, reverse('accounts:language'))

    def test_switching_to_chichewa_renders_chichewa_chrome(self):
        self.client.post(reverse('accounts:language'), {'language': 'ny', 'next': '/'})
        response = self.client.get(reverse('core:home'))
        self.assertContains(response, 'lang="ny"')
        self.assertContains(response, 'Msika')
        self.assertContains(response, 'selected>Chichewa')

    def test_switching_back_to_english(self):
        self.client.post(reverse('accounts:language'), {'language': 'ny', 'next': '/'})
        self.client.post(reverse('accounts:language'), {'language': 'en', 'next': '/'})
        response = self.client.get(reverse('marketplace:list'))
        self.assertContains(response, 'Marketplace')
        self.assertContains(response, 'selected>English')

    def test_switching_language_saves_preference_and_sets_cookie(self):
        user = get_user_model().objects.create_user(phone_number='+265994444444', password='FarmStrong123!', full_name='Lang Farmer')
        self.client.force_login(user)
        response = self.client.post(reverse('accounts:language'), {'language': 'ny', 'next': '/'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')
        self.assertEqual(response.cookies[settings.LANGUAGE_COOKIE_NAME].value, 'ny')
        user.refresh_from_db()
        self.assertEqual(user.preferred_language, 'ny')

    def test_switching_language_rejects_external_redirect(self):
        response = self.client.post(reverse('accounts:language'), {'language': 'ny', 'next': 'https://evil.example/phish'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/')


class DashboardWeatherCalendarTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(phone_number='+265995555555', password='FarmStrong123!', full_name='Dash Farmer')
        self.client.force_login(self.user)

    def test_weather_and_calendar_live_inside_dashboard(self):
        fake_weather = {'current': {'temperature': 28.0, 'label': 'Clear sky', 'icon': 'bi-sun', 'humidity': 50, 'wind_speed': 10}, 'daily': [{'date': '2026-12-14', 'label': 'Clear sky', 'icon': 'bi-sun', 'temperature_min': 18.0, 'temperature_max': 30.0, 'precipitation_probability': 10}]}
        with patch('core.views.fetch_weather', return_value=fake_weather):
            response = self.client.get(reverse('core:dashboard'))
        self.assertContains(response, 'Farm weather')
        self.assertContains(response, '28.0')
        self.assertContains(response, 'In season this month')
        self.assertContains(response, 'Use my location')
        self.assertContains(response, 'Open-Meteo')
        self.assertContains(response, 'Rain chance')
        self.assertContains(response, 'data-weather-refresh')
        self.assertContains(response, reverse('agriculture:weather'))
        self.assertContains(response, reverse('agriculture:crop_calendar'))

    def test_weather_and_calendar_are_not_in_top_navbar(self):
        from agriculture.weather_service import WeatherUnavailable
        with patch('core.views.fetch_weather', side_effect=WeatherUnavailable('down')):
            response = self.client.get(reverse('core:dashboard'))
        navbar = response.content.split(b'</nav>')[0]
        self.assertNotIn(reverse('agriculture:weather').encode(), navbar)
        self.assertNotIn(reverse('agriculture:crop_calendar').encode(), navbar)

    def test_dashboard_shows_weather_unavailable_gracefully(self):
        from agriculture.weather_service import WeatherUnavailable
        with patch('core.views.fetch_weather', side_effect=WeatherUnavailable('down')):
            response = self.client.get(reverse('core:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Weather is unavailable')

    def test_catalogue_crops_and_animals_each_in_two_rows(self):
        from agriculture.models import Crop, AnimalSpecies
        Crop.objects.create(name='Maize')
        AnimalSpecies.objects.create(name='Goat')
        response = self.client.get(reverse('agriculture:catalogue'))
        self.assertContains(response, 'catalogue-two-rows', count=2)
        self.assertContains(response, 'Maize')
        self.assertContains(response, 'Goat')


class BackButtonTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(phone_number='+265998888888', password='FarmStrong123!', full_name='Back Farmer')
        from subscriptions.models import PackageDefinition, Subscription
        from django.utils import timezone
        from datetime import timedelta
        package, _ = PackageDefinition.objects.get_or_create(code='COMPLETE', defaults={'name': 'Mlimi Complete', 'monthly_scan_allowance': 30, 'is_active': True})
        Subscription.objects.create(user=self.user, package=package, duration='trial', start_date=timezone.now(), end_date=timezone.now() + timedelta(days=7), status='trial')
        self.client.force_login(self.user)

    def test_catalogue_back_to_home(self):
        response = self.client.get(reverse('agriculture:catalogue'))
        self.assertContains(response, 'Back to home')
        self.assertContains(response, 'bi-arrow-left')
        self.assertContains(response, f'href="{reverse("core:home")}"')

    def test_marketplace_detail_back_to_marketplace(self):
        from marketplace.models import Listing
        listing = Listing.objects.create(seller=self.user, title='Maize', category='Crops', description='Dry', quantity='10', unit='kg', price_mwk=1000, district='Lilongwe')
        response = self.client.get(reverse('marketplace:detail', kwargs={'pk': listing.pk}))
        self.assertContains(response, 'Back to marketplace')
        self.assertContains(response, f'href="{reverse("marketplace:list")}"')

    def test_weather_page_back_to_dashboard(self):
        with patch('agriculture.views.fetch_weather', return_value={'current': {}, 'daily': []}):
            response = self.client.get(reverse('agriculture:weather'))
        self.assertContains(response, 'Back to dashboard')
        self.assertContains(response, f'href="{reverse("core:dashboard")}"')

    def test_scanner_detail_back_to_scanner(self):
        from scanner.models import ScanResult
        scan = ScanResult.objects.create(user=self.user, image='scans/leaf.jpg', category='crop', subject_name='Maize')
        response = self.client.get(reverse('scanner:detail', kwargs={'pk': scan.pk}))
        self.assertContains(response, 'Back to scanner')
        self.assertContains(response, f'href="{reverse("scanner:scan")}"')

    def test_plans_back_button_depends_on_login(self):
        self.assertContains(self.client.get(reverse('subscriptions:plans')), 'Back to dashboard')
        self.client.logout()
        self.assertContains(self.client.get(reverse('subscriptions:plans')), 'Back to home')
