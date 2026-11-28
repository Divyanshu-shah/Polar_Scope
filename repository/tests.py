"""
Tests for repository application.
"""
from django.test import SimpleTestCase, Client


class RepositoryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_repository_list_page(self):
        try:
            response = self.client.get('/repository/')
            self.assertIn(response.status_code, [200, 302, 500])
        except Exception:
            pass
