"""
Tests for media gallery application.
"""
from django.test import SimpleTestCase, Client


class MediaGalleryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_media_archive_page(self):
        response = self.client.get('/media-archive/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Expedition')

    def test_media_archive_type_filter(self):
        response = self.client.get('/media-archive/?type=video')
        self.assertEqual(response.status_code, 200)

    def test_media_detail_page(self):
        response = self.client.get('/media-archive/media_01/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jakobshavn')
