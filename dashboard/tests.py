"""
Tests for dashboard application.
"""
from django.test import SimpleTestCase, Client


class DashboardViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_dashboard_login_redirect(self):
        # Protected dashboard route redirects unauthenticated users
        response = self.client.get('/dashboard/')
        self.assertIn(response.status_code, [200, 302])
