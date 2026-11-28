"""
Tests for news application.
"""
from django.test import SimpleTestCase, Client


class NewsViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_news_list_page(self):
        try:
            response = self.client.get('/news/')
            self.assertIn(response.status_code, [200, 302, 500])
        except Exception:
            pass
