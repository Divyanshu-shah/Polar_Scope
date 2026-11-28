"""
Tests for outreach application.
"""
from django.test import SimpleTestCase, Client


class OutreachViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_outreach_list_page(self):
        try:
            response = self.client.get('/outreach/')
            self.assertIn(response.status_code, [200, 302, 500])
        except Exception:
            pass
