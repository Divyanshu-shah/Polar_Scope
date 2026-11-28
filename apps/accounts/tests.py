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

    @patch('apps.accounts.views.SessionRepository.create_session', return_value='test-session-key')
    @patch('apps.accounts.views.UserRepository.create_user', return_value='new-user-id')
    @patch('apps.accounts.views.UserRepository.find_by_username', return_value=None)
    @patch('apps.accounts.views.UserRepository.find_by_email', return_value=None)
    def test_registration_creates_account_and_logs_in(self, mock_email, mock_username, mock_create, mock_session):
        response = self.client.post('/accounts/register/', {
            'username': 'newuser',
            'display_name': 'New User',
            'email': 'newuser@gmail.com',
            'password': 'password123',
            'password_confirm': 'password123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(mock_create.called)


    @patch('apps.accounts.views.SessionRepository.create_session', return_value='test-session-key')
    @patch('apps.accounts.views.UserRepository.authenticate', return_value={'_id': 'user123', 'username': 'testuser'})
    def test_login_with_username_or_email(self, mock_auth, mock_session):
        response = self.client.post('/accounts/login/', {'email': 'testuser', 'password': 'password123'})
        self.assertEqual(response.status_code, 302)
        mock_auth.assert_called_once_with('testuser', 'password123')

    @patch('apps.accounts.views.SessionRepository.create_session', return_value='test-session-key')
    @patch('apps.accounts.views.UserRepository.create_user', return_value='new-user-id')
    @patch('apps.accounts.views.UserRepository.find_by_username', return_value=None)
    @patch('apps.accounts.views.UserRepository.find_by_email', return_value=None)
    def test_registration_creates_account_and_logs_in(self, mock_email, mock_username, mock_create, mock_session):
        response = self.client.post('/accounts/register/', {
            'username': 'newuser',
            'display_name': 'New User',
            'email': 'newuser@gmail.com',
            'password': 'password123',
            'password_confirm': 'password123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(mock_create.called)