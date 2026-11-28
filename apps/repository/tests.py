"""
Tests for repository application.
"""
from django.test import SimpleTestCase, Client


class RepositoryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_repository_list_page(self):
        response = self.client.get('/repository/')
        self.assertEqual(response.status_code, 200)

    def test_repository_search_filter(self):
        response = self.client.get('/repository/?q=arctic')
        self.assertEqual(response.status_code, 200)
