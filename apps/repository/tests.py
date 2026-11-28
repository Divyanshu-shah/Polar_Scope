"""
Tests for repository application.
"""
from unittest.mock import patch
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

    @patch('apps.repository.views.CategoryRepository.all_sorted', return_value=[])
    @patch('apps.repository.views.ResourceRepository.count_published', return_value=1)
    @patch('apps.repository.views.ResourceRepository.published', return_value=[
        {
            'id': 'res-1',
            'title': 'Legacy Path Resource',
            'resource_type': 'dataset',
            'image': 'img/resources/ds-01-cryosat-ice.jpg',
        }
    ])
    def test_repository_normalizes_legacy_img_path(self, *_mocks):
        response = self.client.get('/repository/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/images/resources/ds-01-cryosat-ice.jpg')
        self.assertNotContains(response, '/static/img/resources/ds-01-cryosat-ice.jpg')
