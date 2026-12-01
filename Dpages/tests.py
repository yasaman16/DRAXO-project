from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import GameEvent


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
