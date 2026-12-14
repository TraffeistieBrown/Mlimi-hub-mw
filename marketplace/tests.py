from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Listing


class MarketplaceSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.seller = get_user_model().objects.create_user(
            phone_number='+265991234567', password='FarmStrong123!', full_name='Chisomo Banda'
        )
        cls.url = reverse('marketplace:list')

    def make_listing(self, title, **kwargs):
        defaults = dict(
            seller=self.seller, category='Crops', description='Fresh produce',
            quantity='50', unit='kg', price_mwk=1200, district='Lilongwe',
        )
        defaults.update(kwargs)
        return Listing.objects.create(title=title, **defaults)

    def titles(self, response):
        return {item.title for item in response.context['listings']}

    def test_no_query_lists_active_listings_only(self):
        self.make_listing('Sweet Potatoes')
        self.make_listing('Sold Maize', status='sold')
        self.make_listing('Hidden Tomatoes', status='hidden')
        response = self.client.get(self.url)
        self.assertEqual(self.titles(response), {'Sweet Potatoes'})
        self.assertEqual(response.context['query'], '')

    def test_search_matches_title_case_insensitively(self):
        self.make_listing('Sweet Potatoes')
        self.make_listing('Goat')
        response = self.client.get(self.url, {'q': 'sweet'})
        self.assertEqual(self.titles(response), {'Sweet Potatoes'})
        self.assertContains(response, 'Search')
        self.assertContains(response, 'Sweet Potatoes')

    def test_search_matches_description_category_district_and_seller(self):
        self.make_listing('Orange Fleshed Tubers', description='Vitamin rich vine cuttings')
        self.make_listing('Boer Goats', category='Livestock', district='Mzuzu')
        self.make_listing('Casual Listing')
        for query, expected_title in (('vine', 'Orange Fleshed Tubers'), ('livestock', 'Boer Goats'), ('mzuzu', 'Boer Goats')):
            with self.subTest(query=query):
                response = self.client.get(self.url, {'q': query})
                self.assertEqual(self.titles(response), {expected_title})
        # All three listings share the same seller, so a seller search returns all of them.
        response = self.client.get(self.url, {'q': 'chisomo'})
        self.assertEqual(len(response.context['listings']), 3)

    def test_multi_word_search_requires_every_term(self):
        self.make_listing('Sweet Potatoes', district='Lilongwe')
        self.make_listing('Sweet Maize', district='Blantyre')
        response = self.client.get(self.url, {'q': 'sweet lilongwe'})
        self.assertEqual(self.titles(response), {'Sweet Potatoes'})

    def test_no_match_returns_empty_results_with_query_preserved(self):
        self.make_listing('Sweet Potatoes')
        response = self.client.get(self.url, {'q': 'tractor'})
        self.assertEqual(response.context['listings'], [])
        self.assertEqual(response.context['query'], 'tractor')
        self.assertEqual(response.context['result_count'], 0)
        self.assertContains(response, 'No results for')
        self.assertContains(response, 'Clear search')

    def test_search_param_alias(self):
        self.make_listing('Sweet Potatoes')
        response = self.client.get(self.url, {'search': 'potatoes'})
        self.assertEqual(self.titles(response), {'Sweet Potatoes'})
