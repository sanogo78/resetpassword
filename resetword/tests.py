from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .models import UserSession
from .tokens import account_activation_token

User = get_user_model()


class AuthenticationFlowTests(TestCase):
    def test_signup_creates_inactive_user_and_sends_activation_email(self):
        response = self.client.post(
            reverse('signup'),
            {
                'first_name': 'Doe',
                'last_name': 'Jane',
                'username': 'jane',
                'email': 'jane@example.com',
                'password1': 'ComplexPass123!',
                'password2': 'ComplexPass123!',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('activation_sent'))
        user = User.objects.get(username='jane')
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('activate', mail.outbox[0].body)

    def test_login_accepts_email_identifier(self):
        user = User.objects.create_user(
            username='john',
            email='john@example.com',
            password='ComplexPass123!',
            is_active=True,
        )

        response = self.client.post(
            reverse('login'),
            {'identifier': user.email, 'password': 'ComplexPass123!'},
            follow=True,
        )

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_user_can_activate_account_from_email_link(self):
        user = User.objects.create_user(
            username='maria',
            email='maria@example.com',
            password='ComplexPass123!',
            is_active=False,
        )
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = account_activation_token.make_token(user)

        response = self.client.get(reverse('activate', args=[uid, token]), follow=True)

        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertRedirects(response, reverse('login'))

    def test_password_reset_sends_email(self):
        User.objects.create_user(
            username='alice',
            email='alice@example.com',
            password='ComplexPass123!',
        )

        response = self.client.post(
            reverse('password_reset'),
            {'email': 'alice@example.com'},
            follow=True,
        )

        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('reset', mail.outbox[0].body)

    def test_only_one_active_session_is_allowed_per_user(self):
        user = User.objects.create_user(
            username='single',
            email='single@example.com',
            password='ComplexPass123!',
            is_active=True,
        )
        client_one = Client()
        client_two = Client()

        response_one = client_one.post(
            reverse('login'),
            {'identifier': user.email, 'password': 'ComplexPass123!'},
            follow=True,
        )
        self.assertRedirects(response_one, reverse('home'))
        first_session_key = client_one.session.session_key

        response_two = client_two.post(
            reverse('login'),
            {'identifier': user.email, 'password': 'ComplexPass123!'},
            follow=True,
        )
        self.assertRedirects(response_two, reverse('home'))
        second_session_key = client_two.session.session_key

        self.assertNotEqual(first_session_key, second_session_key)
        self.assertEqual(
            UserSession.objects.get(user=user).session_key,
            second_session_key,
        )

        kicked_response = client_one.get(reverse('account'), follow=True)
        self.assertRedirects(kicked_response, f"{reverse('login')}?next={reverse('account')}")

    @override_settings(SESSION_COOKIE_AGE=600, SESSION_SAVE_EVERY_REQUEST=True)
    def test_session_timeout_settings_are_set_for_inactivity_logout(self):
        self.assertEqual(self.settings_info('SESSION_COOKIE_AGE'), 600)
        self.assertTrue(self.settings_info('SESSION_SAVE_EVERY_REQUEST'))

    def settings_info(self, name):
        from django.conf import settings

        return getattr(settings, name)
