"""
Tests for news application.
"""
from django.test import SimpleTestCase, Client


class NewsViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_news_list_page(self):
        response = self.client.get('/news/')
        self.assertEqual(response.status_code, 200)
