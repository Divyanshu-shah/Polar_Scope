"""
Tests for core application.
"""
from django.test import SimpleTestCase, Client


class CoreViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page_status(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_about_page_status(self):
        response = self.client.get('/about/')
        self.assertEqual(response.status_code, 200)

    def test_custom_404_handler(self):
        response = self.client.get('/nonexistent-polar-route-404/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Station Unreachable', status_code=404)
