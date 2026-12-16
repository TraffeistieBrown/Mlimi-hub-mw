from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import PackageDefinition, Subscription


class TrialVisibilityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.package, _ = PackageDefinition.objects.get_or_create(code='COMPLETE', defaults={'name': 'Mlimi Complete', 'monthly_scan_allowance': 30})

    def make_user(self, phone, **kwargs):
        return get_user_model().objects.create_user(phone_number=phone, password='FarmStrong123!', full_name='Package Farmer', **kwargs)

    def subscribe(self, user, status):
        return Subscription.objects.create(
            user=user, package=self.package, status=status, duration='monthly' if status != 'trial' else 'trial',
            start_date=timezone.now() - timedelta(days=1), end_date=timezone.now() + timedelta(days=30),
        )

    def test_anonymous_sees_trial_cta(self):
        self.assertContains(self.client.get(reverse('core:home')), 'Start free trial')

    def test_logged_in_without_package_sees_trial_cta_to_plans(self):
        user = self.make_user('+265991010101')
        self.client.force_login(user)
        response = self.client.get(reverse('core:home'))
        self.assertContains(response, 'Start free trial')
        self.assertContains(response, reverse('subscriptions:plans'))
        self.assertContains(self.client.get(reverse('subscriptions:plans')), 'Try first')

    def test_trial_used_user_does_not_see_trial_button_on_plans(self):
        user = self.make_user('+265991020202', trial_used=True)
        self.client.force_login(user)
        response = self.client.get(reverse('subscriptions:plans'))
        self.assertNotContains(response, 'Try first')
        self.assertContains(response, 'already been used')

    def test_trial_user_sees_no_start_trial_cta(self):
        user = self.make_user('+265991030303')
        self.subscribe(user, 'trial')
        self.client.force_login(user)
        self.assertNotContains(self.client.get(reverse('core:home')), 'Start free trial')
        plans = self.client.get(reverse('subscriptions:plans'))
        self.assertNotContains(plans, 'Try first')
        self.assertContains(plans, 'free trial until')

    def test_paid_user_sees_no_trial_anywhere_and_current_package(self):
        user = self.make_user('+265991040404')
        self.subscribe(user, 'active')
        self.client.force_login(user)
        home = self.client.get(reverse('core:home'))
        self.assertNotContains(home, 'Start free trial')
        self.assertContains(home, 'Go to dashboard')
        plans = self.client.get(reverse('subscriptions:plans'))
        self.assertNotContains(plans, 'Try first')
        self.assertNotContains(plans, '7-day trial')
        self.assertContains(plans, 'Current package')
        self.assertContains(plans, 'No trial is needed')

    def test_trial_post_is_blocked_for_paid_user(self):
        user = self.make_user('+265991050505')
        self.subscribe(user, 'active')
        self.client.force_login(user)
        response = self.client.post(reverse('subscriptions:trial_or_plans'), {'action': 'trial'})
        self.assertRedirects(response, reverse('subscriptions:plans'))
        self.assertEqual(Subscription.objects.filter(user=user, status='trial').count(), 0)
        self.assertFalse(user.trial_used)

    def test_trial_post_is_blocked_for_user_already_on_trial(self):
        user = self.make_user('+265991060606', trial_used=True)
        self.subscribe(user, 'trial')
        self.client.force_login(user)
        response = self.client.post(reverse('subscriptions:trial_or_plans'), {'action': 'trial'})
        self.assertRedirects(response, reverse('subscriptions:plans'))
        self.assertEqual(Subscription.objects.filter(user=user, status='trial').count(), 1)

    def test_trial_post_still_works_for_eligible_user(self):
        user = self.make_user('+265991070707')
        self.client.force_login(user)
        from unittest.mock import patch
        from agriculture.weather_service import WeatherUnavailable
        with patch('core.views.fetch_weather', side_effect=WeatherUnavailable('test')):
            response = self.client.post(reverse('subscriptions:trial_or_plans'), {'action': 'trial'})
            self.assertRedirects(response, reverse('core:dashboard'))
        self.assertEqual(Subscription.objects.filter(user=user, status='trial').count(), 1)
        user.refresh_from_db()
        self.assertTrue(user.trial_used)
