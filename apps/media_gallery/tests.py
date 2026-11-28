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
