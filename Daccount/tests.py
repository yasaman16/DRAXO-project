from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .middleware import SessionIdleTimeoutMiddleware


class AccountFlowTests(TestCase):
    password = 'm5$pN9!wZ2#qL8'

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username='shopper', password=cls.password)

    def test_login_returns_to_requested_page(self):
        login_url = reverse('Daccount:login')
        cart_url = reverse('Dorder:cart_detail')
        sign_in = self.client.get(cart_url, follow=True)
        self.assertEqual(sign_in.context['next'], cart_url)
        self.assertContains(sign_in, f'name="next" value="{cart_url}"')

        response = self.client.post(login_url, {
            'username': self.user.username,
            'password': self.password,
            'next': cart_url,
        })
        self.assertRedirects(response, cart_url)
        self.assertEqual(self.client.session['_auth_user_id'], str(self.user.pk))

    def test_login_defaults_to_home(self):
        response = self.client.post(reverse('Daccount:login'), {
            'username': self.user.username,
            'password': self.password,
        })
        self.assertRedirects(response, reverse('Dpages:home'))

    def test_login_ignores_external_destination(self):
        response = self.client.post(reverse('Daccount:login'), {
            'username': self.user.username,
            'password': self.password,
            'next': 'https://example.com/',
        })
        self.assertRedirects(response, reverse('Dpages:home'))

    def test_invalid_login_preserves_internal_destination(self):
        profile_url = reverse('Daccount:profile')
        response = self.client.post(reverse('Daccount:login'), {
            'username': self.user.username,
            'password': 'incorrect',
            'next': profile_url,
        })
        self.assertTrue(response.context['form'].errors)
        self.assertContains(response, f'name="next" value="{profile_url}"')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_valid_signup_creates_authenticated_account(self):
        response = self.client.post(reverse('Daccount:signup'), {
            'username': 'new-shopper',
            'password1': self.password,
            'password2': self.password,
        })
        account = get_user_model().objects.get(username='new-shopper')
        self.assertTrue(account.check_password(self.password))
        self.assertRedirects(response, reverse('Dpages:home'))
        self.assertEqual(self.client.session['_auth_user_id'], str(account.pk))

    def test_invalid_signup_does_not_create_account(self):
        response = self.client.post(reverse('Daccount:signup'), {
            'username': 'new-shopper',
            'password1': self.password,
            'password2': 'mismatched',
        })
        self.assertIn('password2', response.context['form'].errors)
        self.assertFalse(get_user_model().objects.filter(username='new-shopper').exists())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_requires_post_with_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        logout_url = reverse('Daccount:logout')
        for url in (reverse('Daccount:profile'), reverse('Dpages:home')):
            self.assertContains(client.get(url), f'action="{logout_url}" method="post"')

        self.assertEqual(client.get(logout_url).status_code, 405)
        self.assertEqual(client.post(logout_url).status_code, 403)
        self.assertIn('_auth_user_id', client.session)

        response = client.post(logout_url, {'csrfmiddlewaretoken': client.cookies['csrftoken'].value})
        self.assertRedirects(response, reverse('Dpages:home'))
        self.assertNotIn('_auth_user_id', client.session)


class SessionIdleTimeoutTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='idle-test')
        self.client.force_login(self.user)
        self.profile_url = reverse('Daccount:profile')

    @patch('Daccount.middleware.time')
    def test_activity_renews_idle_timeout(self, clock):
        timeout = SessionIdleTimeoutMiddleware.idle_timeout
        for timestamp in (100, 100 + timeout - 1, 100 + 2 * (timeout - 1)):
            clock.time.return_value = timestamp
            self.assertEqual(self.client.get(self.profile_url).status_code, 200)

    @patch('Daccount.middleware.time')
    def test_inactive_session_expires_at_three_days(self, clock):
        clock.time.return_value = 100
        self.assertEqual(self.client.get(self.profile_url).status_code, 200)

        clock.time.return_value += 3 * 24 * 60 * 60
        self.assertRedirects(
            self.client.get(self.profile_url),
            f"{reverse('Daccount:login')}?next={self.profile_url}",
            fetch_redirect_response=False,
        )
        self.assertNotIn('_auth_user_id', self.client.session)
