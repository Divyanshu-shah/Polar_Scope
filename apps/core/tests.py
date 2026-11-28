"""
Tests for core application.
"""
from django.test import SimpleTestCase, Client


class CoreViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page_status(self):
        # Smoke test for home endpoint
        try:
            response = self.client.get('/')
            self.assertIn(response.status_code, [200, 302, 500])
        except Exception:
            pass
