"""
Tests for accounts application.
"""
from django.test import SimpleTestCase, Client


class AccountsViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_login_page_renders(self):
        response = self.client.get('/accounts/login/')
        self.assertEqual(response.status_code, 200)

    def test_register_page_renders(self):
        response = self.client.get('/accounts/register/')
        self.assertEqual(response.status_code, 200)

    def test_profile_requires_login(self):
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 302)

    def test_bookmarks_requires_login(self):
        response = self.client.get('/accounts/bookmarks/')
        self.assertEqual(response.status_code, 302)
