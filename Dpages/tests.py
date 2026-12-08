from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape
from django.utils.text import slugify

from .battle_royale_gear import GUIDES
from .models import GameBuild, GameEvent


class GameToolsTests(TestCase):
    def test_battle_royale_catalog_renders_each_weapons_attachments(self):
        for tool, guide in GUIDES.items():
            url = reverse('Dpages:tool_catalog', args=[tool])
            for name, _, category, gear in guide['weapons']:
                with self.subTest(tool=tool, weapon=name):
                    response = self.client.get(url, {'weapon': slugify(name), 'category': category})
                    self.assertContains(response, f'<bdi>{escape(name)}</bdi>', html=True)
                    self.assertContains(response, 'id="gear-attachments"')
                    self.assertContains(response, 'class="codm-build gear-slot"', count=len(gear.split()))
                    for token in gear.split():
                        _, keys = token.split(':')
                        for key in keys.split(','):
                            part, description = guide['parts'][key]
                            self.assertContains(response, f'<bdi lang="en">{escape(part)}</bdi>', html=True)
                            self.assertContains(response, f'<p>{escape(description)}</p>', html=True)

    def test_tools_and_filtered_catalog(self):
        cod = reverse('Dpages:tool_catalog', args=['codm-loadouts'])
        clash = reverse('Dpages:tool_catalog', args=['clash-decks'])
        self.assertContains(self.client.get(reverse('Dpages:tools')), cod)
        self.assertContains(self.client.get(reverse('Dpages:tools')), clash)
        response = self.client.get(cod, {'q': 'ام فور', 'mode': 'br'})
        self.assertContains(response, 'm4-br')
        self.assertNotContains(response, 'm4-mp')
        self.assertContains(self.client.get(clash), 'hog-cycle')

    def test_build_details_hide_drafts_and_cross_game_urls(self):
        detail = reverse('Dpages:tool_build', args=['codm-loadouts', 'm4-mp'])
        self.assertContains(self.client.get(detail), 'MIP Light')
        self.assertEqual(self.client.get('/tools/clash-decks/m4-mp/').status_code, 404)
        GameBuild.objects.filter(slug='m4-mp').update(published=False)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_clash_deck_search_and_builder_prefill(self):
        catalog = reverse('Dpages:tool_catalog', args=['clash-decks'])
        response = self.client.get(catalog, {'q': 'هوگ فایربال', 'deck': 'hog-cycle'})
        self.assertEqual([deck['build'].slug for deck in response.context['decks']], ['hog-cycle'])
        self.assertEqual(len(response.context['selected_cards']), 8)
        self.assertContains(response, 'art/royale-cards/hog-rider.png')
        self.assertContains(response, 'link.clashroyale.com')
        draft = GameBuild.objects.get(slug='hog-cycle')
        draft.published = False
        draft.save(update_fields=['published'])
        response = self.client.get(catalog, {'q': 'هوگ فایربال', 'deck': 'hog-cycle'})
        self.assertEqual(response.context['decks'], [])
        self.assertEqual(response.context['selected_cards'], [])

    def test_clash_finder_intersects_cards_and_elixir(self):
        catalog = reverse('Dpages:tool_catalog', args=['clash-decks'])
        response = self.client.get(catalog, {'include': ['furnace', 'graveyard'], 'exclude': ['the-log'], 'elixir': 'medium'})
        self.assertEqual([deck['build'].slug for deck in response.context['finder_decks']], ['graveyard-arena'])
        self.assertContains(response, 'art/royale-cards/furnace-ev1.png')
        self.assertContains(response, 'art/royale-cards/ice-wizard-hero.png')
        response = self.client.get(catalog, {'include': ['graveyard'], 'exclude': ['furnace'], 'elixir': 'light'})
        self.assertEqual(response.context['finder_decks'], [])


class HomeMarketTests(TestCase):
    def test_package_links_open_each_game_store(self):
        home = self.client.get(reverse('Dpages:home'), {'game': 'free-fire', 'q': 'CP'})
        for slug in ('pubg-mobile', 'call-of-duty-mobile', 'free-fire', 'clash-royale', 'clash-of-clans'):
            with self.subTest(game=slug):
                url = reverse('Dstore:category_detail', args=[slug])
                self.assertContains(
                    home, f'<a class="market-cta" href="{url}">مشاهده بسته‌ها</a>', html=True,
                )
                template = {
                    'pubg-mobile': 'Dstore/pubg_store.html',
                    'call-of-duty-mobile': 'Dstore/cod_store.html',
                    'free-fire': 'Dstore/fire_store.html',
                    'clash-royale': 'Dstore/royale_store.html',
                    'clash-of-clans': 'Dstore/clans_store.html',
                }.get(slug, 'Dstore/category_detail.html')
                self.assertTemplateUsed(self.client.get(url), template)
        self.assertNotContains(home, '<a class="text-link" href="#packs">ماشین‌حساب خرید</a>', html=True)


class GameEventsTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.event = GameEvent.objects.create(
            game_slug='pubg-mobile', title='جشن زمستانی', capacity=1, published=True,
            registration_opens=now - timedelta(days=1), registration_closes=now + timedelta(hours=1),
            starts_at=now + timedelta(hours=2), ends_at=now + timedelta(hours=3),
        )
        self.events_url = reverse('Dpages:game_events', args=['pubg-mobile'])
        self.join_url = reverse('Dpages:join_event', args=['pubg-mobile', self.event.pk])

    def test_calendar_and_game_filters(self):
        self.assertContains(self.client.get(reverse('Dpages:events')), self.event.title)
        response = self.client.get(self.events_url)
        self.assertContains(response, 'شروع به وقت تهران')
        self.assertContains(response, 'حداکثر ظرفیت')
        self.assertNotContains(
            self.client.get(reverse('Dpages:game_events', args=['free-fire'])), self.event.title,
        )
        home = self.client.get(reverse('Dpages:home'))
        self.assertContains(home, reverse('Dpages:game_detail', args=['pubg-mobile']))
        self.assertContains(home, self.events_url)

    def test_registration_respects_capacity_and_uniqueness(self):
        accounts = get_user_model().objects
        self.assertEqual(self.client.get(self.join_url).status_code, 405)
        self.assertEqual(self.client.post(self.join_url).status_code, 302)
        self.assertEqual(self.event.registrations.count(), 0)
        self.client.force_login(accounts.create_user(username='first'))
        self.assertRedirects(self.client.post(self.join_url), self.events_url + f'#event-{self.event.pk}')
        self.client.post(self.join_url)
        self.client.force_login(accounts.create_user(username='second'))
        self.client.post(self.join_url)
        self.assertEqual(self.event.registrations.count(), 1)
        self.assertContains(self.client.get(self.events_url), 'ظرفیت تکمیل')
