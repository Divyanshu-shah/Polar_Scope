"""
Tests for accounts application.
"""
from django.test import SimpleTestCase, Client


class AccountsViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_login_page_renders(self):
        response = self.client.get('/accounts/login/')
        self.assertIn(response.status_code, [200, 302])
