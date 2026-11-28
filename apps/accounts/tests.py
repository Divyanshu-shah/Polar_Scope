"""
Tests for accounts application.
"""
from unittest.mock import patch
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

    @patch('apps.accounts.views.SessionRepository.create_session', return_value='test-session-key')
    @patch('apps.accounts.views.UserRepository.authenticate', return_value={'_id': 'user123', 'username': 'testuser'})
    def test_login_with_username_or_email(self, mock_auth, mock_session):
        response = self.client.post('/accounts/login/', {'email': 'testuser', 'password': 'password123'})
        self.assertEqual(response.status_code, 302)
        mock_auth.assert_called_once_with('testuser', 'password123')

    @patch('apps.accounts.views.BookmarkRepository.user_bookmarks', return_value=[])
    @patch('apps.accounts.views.UserRepository.update_by_id', return_value=True)
    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_profile_page_displays_current_day_and_time(self, mock_find_user, mock_get_sess, mock_update, mock_bookmarks):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {
            '_id': 'user123',
            'username': 'newscientist',
            'display_name': 'New Scientist',
            'email': 'scientist@polarscope.org',
            'role': 'user',
            'created_at': None,
        }
        self.client.cookies['polar_session'] = 'mock-session-cookie'
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Current Visit')
        self.assertContains(response, 'Active Session')
        self.assertTrue(mock_update.called)
