from unittest.mock import patch
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from Dorder.models import Order, OrderItem
from Dstore.models import Category, Product

from .middleware import SessionIdleTimeoutMiddleware
from .player import COMIC_AVATARS, PLAYER_AVATARS, PLAYER_RANKS, PlayerGame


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

    def test_cod_orders_keeps_products_link_after_sign_in(self):
        catalog_url = reverse('Dstore:category_detail', args=['call-of-duty-mobile'])
        profile_url = f"{reverse('Daccount:profile')}?shop=call-of-duty-mobile"
        self.assertContains(self.client.get(catalog_url), f'href="{profile_url}">سفارش‌ها</a>')

        sign_in = self.client.get(profile_url, follow=True)
        self.assertEqual(sign_in.context['next'], profile_url)
        dashboard = self.client.post(reverse('Daccount:login'), {
            'username': self.user.username,
            'password': self.password,
            'next': sign_in.context['next'],
        }, follow=True)
        self.assertRedirects(dashboard, profile_url)
        self.assertContains(dashboard, f'href="{catalog_url}#cod-products">صفحه محصولات</a>')
        self.assertContains(self.client.get(catalog_url), 'id="cod-products"')

        dashboard = self.client.get(reverse('Daccount:profile'), {'shop': 'https://other.example/'})
        self.assertContains(dashboard, f'href="{reverse("Dstore:store_home")}">صفحه محصولات</a>')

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
            'player_game': 'codm',
            'player_name': 'Night Pilot',
            'player_rank': 'pro',
            'player_avatar': 'diamond',
            'password1': self.password,
            'password2': self.password,
        })
        account = get_user_model().objects.get(username='new-shopper')
        self.assertTrue(account.check_password(self.password))
        self.assertRedirects(response, reverse('Daccount:profile'))
        self.assertEqual(self.client.session['_auth_user_id'], str(account.pk))
        dashboard = self.client.get(reverse('Daccount:profile'))
        self.assertContains(dashboard, 'Night Pilot')
        self.assertContains(dashboard, 'data-rank="pro"')
        self.assertContains(dashboard, 'player-card player-card-arena')
        self.assertNotContains(dashboard, '/static/Daccount/codm/ranks/pro.png')
        self.assertContains(dashboard, '/static/Daccount/codm/avatars/diamond.png')
        self.assertEqual(account.player_avatar, 'diamond')
        home = self.client.get(reverse('Dpages:home'))
        self.assertContains(home, '/static/Daccount/codm/avatars/diamond.png')
        self.assertNotContains(home, '/static/Daccount/codm/ranks/pro.png')
        self.assertContains(home, 'aria-label="حساب من، Call of Duty: Mobile، Pro"')

        self.client.logout()
        self.assertRedirects(self.client.post(reverse('Daccount:login'), {
            'username': account.username,
            'password': self.password,
        }), reverse('Daccount:profile'))

    def test_signup_has_game_selection_before_account_form(self):
        url = reverse('Daccount:signup')
        self.assertNotContains(self.client.get(url), 'name="password1"')
        form_page = self.client.get(f'{url}?game=codm')
        self.assertContains(form_page, 'name="player_avatar"')
        for avatar in ('diamond', 'star', 'cross', 'shield'):
            self.assertContains(form_page, f'/static/Daccount/codm/avatars/{avatar}.png')

    def test_existing_account_can_add_player_card(self):
        self.client.force_login(self.user)
        url = reverse('Daccount:edit_player')
        self.assertRedirects(self.client.post(url, {
            'player_game': 'codm', 'player_rank': 'legendary',
        }), reverse('Daccount:profile'))
        self.assertContains(self.client.post(url, {
            'player_game': 'codm', 'player_rank': 'invalid',
        }), 'data-rank="legendary"')
        self.user.refresh_from_db()
        self.assertEqual(self.user.player_rank, 'legendary')

    def test_royale_signup_and_dashboard_use_royale_assets(self):
        signup_url = reverse('Daccount:signup')
        profile_url = reverse('Daccount:profile')
        form_page = self.client.get(f'{signup_url}?game=royale')
        avatars = PLAYER_AVATARS[PlayerGame.ROYALE]
        ranks = PLAYER_RANKS[PlayerGame.ROYALE]
        self.assertEqual(len(avatars), 10)
        self.assertEqual(len(ranks), 10)
        for avatar, _ in avatars:
            path = f'Dpages/art/royale-cards/{avatar}.png'
            self.assertContains(form_page, f'/static/{path}')
            self.assertIsNotNone(finders.find(path))
        for rank, label in ranks:
            self.assertContains(form_page, f'<option value="{rank}">{label}</option>', html=True)
            self.assertIsNotNone(finders.find(f'Daccount/royale/ranks/{rank}.png'))
        self.assertNotContains(form_page, '/static/Daccount/codm/avatars/')

        response = self.client.post(signup_url, {
            'username': 'royale-player',
            'player_game': 'royale',
            'player_name': 'Crown Pilot',
            'player_rank': 'ultimate-champion',
            'player_avatar': 'princess',
            'password1': self.password,
            'password2': self.password,
        })
        self.assertRedirects(response, profile_url)
        dashboard = self.client.get(profile_url)
        self.assertContains(dashboard, 'data-rank="ultimate-champion"')
        self.assertContains(dashboard, '/static/Dpages/art/royale-cards/princess.png')
        home = self.client.get(reverse('Dpages:home'))
        self.assertContains(home, '/static/Dpages/art/royale-cards/princess.png')
        self.assertNotContains(home, '/static/Daccount/royale/ranks/ultimate-champion.png')
        self.assertContains(home, 'aria-label="حساب من، Clash Royale، Ultimate Champion"')

    def test_fire_signup_and_rank_theme(self):
        signup = reverse('Daccount:signup')
        page = self.client.get(signup, {'game': 'fire'})
        avatars = PLAYER_AVATARS[PlayerGame.FIRE]
        ranks = PLAYER_RANKS[PlayerGame.FIRE]
        self.assertEqual(len(avatars), 4)
        self.assertEqual(len(ranks), 6)
        for avatar, _ in avatars:
            path = ('Daccount/fire/avatars/moco.png' if avatar == 'moco'
                    else f'Dstore/art/fire-{avatar}.png')
            self.assertContains(page, f'/static/{path}')
            self.assertIsNotNone(finders.find(path))
        for rank, label in ranks:
            self.assertContains(page, f'<option value="{rank}">{label}</option>', html=True)
            self.assertIsNotNone(finders.find(f'Daccount/fire/ranks/{rank}.png'))
        response = self.client.post(signup, {
            'username': 'fire-player', 'player_game': 'fire', 'player_rank': 'fire-heroic',
            'player_avatar': 'moco', 'password1': self.password, 'password2': self.password,
        })
        profile = reverse('Daccount:profile')
        self.assertRedirects(response, profile)
        for url in (profile, reverse('Dpages:home')):
            page = self.client.get(url)
            self.assertContains(page, 'data-rank="fire-heroic"')
            self.assertContains(page, '/static/Daccount/fire/avatars/moco.png')
            self.assertNotContains(page, '/static/Daccount/fire/ranks/fire-heroic.png')

    def test_pubg_rank_and_helmet_avatar_remain_visible(self):
        self.client.force_login(self.user)
        profile = reverse('Daccount:profile')
        picker = self.client.get(profile, {'game': 'pubg'})
        self.assertEqual(len(PLAYER_AVATARS[PlayerGame.PUBG]), 4)
        self.assertEqual(len(PLAYER_RANKS[PlayerGame.PUBG]), 10)
        for avatar, _ in PLAYER_AVATARS[PlayerGame.PUBG]:
            path = f'Daccount/pubg/avatars/{avatar}.png'
            self.assertContains(picker, path)
            self.assertIsNotNone(finders.find(path))
        for rank, _ in PLAYER_RANKS[PlayerGame.PUBG]:
            self.assertIsNotNone(finders.find(f'Daccount/pubg/ranks/{rank}.png'))
        self.assertRedirects(self.client.post(reverse('Daccount:edit_player'), {
            'player_game': 'pubg',
            'player_avatar': 'pubg-helmet-jade',
            'player_rank': 'pubg-ace-master',
        }), profile)
        for url in (profile, reverse('Dpages:home')):
            page = self.client.get(url)
            self.assertContains(page, 'data-rank="pubg-ace-master"')
            self.assertContains(page, 'Daccount/pubg/avatars/pubg-helmet-jade.png')
            self.assertNotContains(page, 'Daccount/pubg/ranks/pubg-ace-master.png')

    def test_game_switch_rejects_rank_and_avatar_from_another_game(self):
        self.user.player_game = 'codm'
        self.user.player_rank = 'pro'
        self.user.player_avatar = 'diamond'
        self.user.save()
        self.client.force_login(self.user)
        profile_url = reverse('Daccount:profile')
        edit_url = reverse('Daccount:edit_player')
        page = self.client.get(f'{profile_url}?game=royale')
        self.assertEqual(page.context['player_form']['player_game'].value(), 'royale')
        self.assertEqual(page.context['player_form']['player_rank'].value(), '')

        invalid = self.client.post(edit_url, {
            'player_game': 'royale', 'player_rank': 'pro', 'player_avatar': 'diamond',
        })
        self.assertIn('player_rank', invalid.context['player_form'].errors)
        self.assertIn('player_avatar', invalid.context['player_form'].errors)
        self.user.refresh_from_db()
        self.assertEqual(self.user.player_game, 'codm')

        response = self.client.post(edit_url, {
            'player_game': 'royale', 'player_rank': 'master-3', 'player_avatar': 'knight',
        })
        self.assertRedirects(response, profile_url)
        self.user.refresh_from_db()
        self.assertEqual((self.user.player_game, self.user.player_rank, self.user.player_avatar),
                         ('royale', 'master-3', 'knight'))

    def test_draxo_avatar_and_color_are_saved_and_only_available_for_draxo(self):
        signup = reverse('Daccount:signup')
        self.assertContains(self.client.get(signup, {'game': 'draxo'}), 'data-draxo-avatar-picker')
        data = {
            'username': 'draxo-avatar', 'player_game': 'draxo', 'player_name': 'آراد',
            'player_avatar': 'draxo-arad', 'player_avatar_color': 'lilac',
            'password1': self.password, 'password2': self.password,
        }
        profile = reverse('Daccount:profile')
        self.assertRedirects(self.client.post(signup, data), profile)
        avatar = 'data-avatar="draxo-arad" data-avatar-color="lilac"'
        self.assertContains(self.client.get(profile), avatar)
        self.assertContains(self.client.get(reverse('Dpages:home')), avatar)
        self.assertIsNotNone(finders.find('Daccount/draxo/avatars/portraits.png'))

        edit = reverse('Daccount:edit_player')
        self.assertRedirects(self.client.post(edit, {
            **data, 'player_avatar': 'draxo-nika', 'player_avatar_color': 'mint',
        }), profile)
        account = get_user_model().objects.get(username=data['username'])
        self.assertEqual((account.player_avatar, account.player_avatar_color), ('draxo-nika', 'mint'))
        invalid = self.client.post(edit, {**data, 'player_game': 'royale'})
        self.assertIn('player_avatar', invalid.context['player_form'].errors)
        self.assertNotIn('player_avatar_color', invalid.context['player_form'].errors)
        self.assertRedirects(self.client.post(edit, {
            'player_game': 'royale', 'player_avatar': 'knight',
        }), profile)
        account.refresh_from_db()
        self.assertEqual(account.player_avatar_color, '')

    def test_comic_avatars_appear_and_save_for_each_game(self):
        self.client.force_login(self.user)
        profile = reverse('Daccount:profile')
        for game, portraits in COMIC_AVATARS.items():
            with self.subTest(game=game):
                picker = self.client.get(profile, {'game': game})
                self.assertIsNotNone(finders.find(f'Daccount/{game}/avatars/portraits-extra.webp'))
                for avatar, _ in portraits:
                    self.assertContains(picker, f'value="{avatar}"')
                avatar = portraits[-1][0]
                self.assertRedirects(self.client.post(reverse('Daccount:edit_player'), {
                    'player_game': game, 'player_avatar': avatar, 'player_avatar_color': 'mint',
                }), profile)
                self.user.refresh_from_db()
                self.assertEqual(self.user.player_avatar, avatar)
                self.assertContains(self.client.get(profile), f'data-avatar="{avatar}" data-avatar-color="mint"')
                self.assertContains(self.client.get(reverse('Dpages:home')), f'data-avatar="{avatar}" data-avatar-color="mint"')

    def test_staff_without_a_player_game_can_preview_draxo_frames(self):
        staff = get_user_model().objects.create_user(username='frame-staff', is_staff=True)
        self.client.force_login(staff)
        profile = reverse('Daccount:profile')

        response = self.client.get(profile)
        self.assertEqual(len(response.context['rank_previews']), 8)
        self.assertNotContains(response, 'id="player-heading"')

        response = self.client.get(profile, {'preview_rank': 'draxo-gold'})
        self.assertContains(response, 'data-rank="draxo-gold" data-game="draxo"')
        self.assertContains(response, 'data-avatar="draxo-roya"')
        self.assertNotContains(response, 'Daccount/draxo/avatars/dragon.webp')
        staff.refresh_from_db()
        self.assertEqual(staff.player_game, '')

    def test_draxo_rank_counts_only_completed_weekly_spend_and_staff_can_preview(self):
        user = self.user
        user.player_game = 'draxo'
        user.date_joined = timezone.now() - timedelta(days=366)
        user.save(update_fields=['player_game', 'date_joined'])
        category = Category.objects.create(name='Test', slug='loyalty-test')
        product = Product.objects.create(category=category, title='Test', slug='loyalty-test', price=1)
        for status, price in (('completed', 2_000_000), ('pending', 3_000_000)):
            order = Order.objects.create(user=user, status=status)
            OrderItem.objects.create(order=order, product=product, quantity=1, price=price)
        self.client.force_login(user)
        profile = reverse('Daccount:profile')
        self.assertContains(self.client.get(profile, {'preview_rank': 'draxo-gold'}), 'data-rank="draxo-steel"')
        order = Order.objects.create(user=user, status='completed')
        OrderItem.objects.create(order=order, product=product, quantity=1, price=1)
        self.assertContains(self.client.get(profile), 'data-rank="draxo-ice"')
        user.is_staff = True
        user.save(update_fields=['is_staff'])
        self.assertContains(self.client.get(profile, {'preview_rank': 'draxo-gold'}), 'data-rank="draxo-gold"')
        self.assertContains(self.client.get(profile), 'data-rank="draxo-ice"')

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
