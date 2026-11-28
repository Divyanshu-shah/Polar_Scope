"""
Tests for outreach application.
"""
from django.test import SimpleTestCase, Client


class OutreachViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_explore_index_page(self):
        response = self.client.get('/explore/')
        self.assertEqual(response.status_code, 200)

    def test_arctic_research_topic_page(self):
        response = self.client.get('/explore/arctic-research/')
        self.assertEqual(response.status_code, 200)
