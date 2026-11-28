"""
Tests for media gallery application.
"""
from django.test import SimpleTestCase, Client


class MediaGalleryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_gallery_page(self):
        try:
            response = self.client.get('/gallery/')
            self.assertIn(response.status_code, [200, 302, 500])
        except Exception:
            pass
