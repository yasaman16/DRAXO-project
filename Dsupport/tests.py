import io
import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse

from .models import ContactMessage, Ticket, TicketMessage


class ContactPageTests(TestCase):
    def test_pages_open_from_the_shared_menu(self):
        about_url = reverse('Dpages:about')
        contact_url = reverse('Dsupport:contact')
        home = self.client.get(reverse('Dpages:home'))
        self.assertContains(home, f'href="{about_url}">درباره ما</a>')
        self.assertContains(home, f'href="{contact_url}">ارتباط با ما</a>')
        self.assertContains(self.client.get(about_url), f'href="{about_url}" aria-current="page"')
        self.assertContains(self.client.get(contact_url), f'href="{contact_url}" aria-current="page"')

    def test_contact_validates_and_registers_message_only_on_post(self):
        url = reverse('Dsupport:contact')
        data = {'email': 'shopper@example.com', 'subject': 'پیگیری', 'message': 'بستهٔ کالاف'}
        self.assertEqual(Client(enforce_csrf_checks=True).post(url, data).status_code, 403)
        response = self.client.post(url, {**data, 'email': 'invalid'})
        self.assertTrue(response.context['form'].has_error('email'))
        self.assertFalse(ContactMessage.objects.exists())

        response = self.client.post(url, data, follow=True)
        self.assertRedirects(response, url)
        self.assertContains(response, 'پیام شما برای پشتیبانی ثبت شد.')
        self.assertEqual(ContactMessage.objects.get().email, data['email'])


class TicketTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.customer = user_model.objects.create_user(username='ticket-customer')
        cls.other_customer = user_model.objects.create_user(username='ticket-other')
        cls.responder = user_model.objects.create_user(username='ticket-staff', is_staff=True)
        cls.responder.user_permissions.add(Permission.objects.get(
            content_type__app_label='Dsupport', codename='change_ticket',
        ))
        user_model.objects.create_user(username='unrelated-staff', is_staff=True)

    def setUp(self):
        self.client.force_login(self.customer)
        self.list_url = reverse('Dsupport:tickets')

    @staticmethod
    def detail_url(ticket):
        return reverse('Dsupport:ticket', args=[ticket.pk])

    def test_staff_queue_reply_and_private_conversation(self):
        self.client.post(self.list_url, {'subject': 'پیگیری', 'body': 'سفارشم نرسید.'})
        ticket = Ticket.objects.get()
        self.assertEqual(ticket.status, Ticket.Status.WAITING)
        self.assertEqual(ticket.assignee, self.responder)
        self.assertEqual(ticket.replies.count(), 1)

        outsider = Client()
        outsider.force_login(self.other_customer)
        self.assertEqual(outsider.get(self.detail_url(ticket), {'fragment': 'conversation'}).status_code, 404)
        self.assertEqual(outsider.post(self.detail_url(ticket), {'body': 'پیام دیگر'}).status_code, 404)

        staff = Client()
        staff.force_login(self.responder)
        admin_url = reverse('admin:Dsupport_ticket_change', args=[ticket.pk])
        self.assertContains(staff.get(admin_url), 'سفارشم نرسید.')
        response = staff.post(admin_url, {
            'assignee': self.responder.pk, 'status': Ticket.Status.WAITING, 'reply': 'سفارش بررسی شد.',
            'replies-TOTAL_FORMS': '0', 'replies-INITIAL_FORMS': '0',
        })
        self.assertEqual(response.status_code, 302)
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, Ticket.Status.ANSWERED)
        self.assertContains(self.client.get(self.detail_url(ticket), {'fragment': 'conversation'}), 'سفارش بررسی شد.')

    def test_guide_without_api_key_and_customer_handoff(self):
        with self.settings(SUPPORT_OPENAI_API_KEY=''):
            self.client.post(self.list_url, {'subject': 'روش خرید', 'body': 'مراحل خرید چیست؟'})
        ticket = Ticket.objects.get()
        self.assertEqual(ticket.status, Ticket.Status.ANSWERED)
        self.assertEqual(ticket.replies.last().kind, TicketMessage.Kind.GUIDE)
        self.client.post(self.detail_url(ticket), {'action': 'staff'})
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, Ticket.Status.WAITING)
        self.assertEqual(ticket.assignee, self.responder)

    @patch('Dsupport.views.ai_answer', return_value='بسته را از فروشگاه انتخاب کن.')
    def test_chat_keeps_assistant_and_staff_replies_in_one_ticket(self, answer):
        url = reverse('Dsupport:chat')
        self.assertEqual(Client().get(url).status_code, 401)
        result = self.client.post(url, {'body': 'روش خرید چیست؟'}).json()
        answer.assert_called_once_with('buy')
        self.assertEqual(result['messages'][-1]['kind'], TicketMessage.Kind.ASSISTANT)
        result = self.client.post(url, {'action': 'staff'}).json()
        self.assertEqual(result['status'], Ticket.Status.WAITING)
        ticket = Ticket.objects.get()
        self.assertEqual(ticket.assignee, self.responder)
        self.client.post(url, {'body': 'هنوز به کمک نیاز دارم.'})
        ticket.replies.create(kind=TicketMessage.Kind.STAFF, body='درخواستت را بررسی می‌کنم.')
        self.assertEqual(self.client.get(url).json()['messages'][-1]['kind'], TicketMessage.Kind.STAFF)
        outsider = Client()
        outsider.force_login(self.other_customer)
        self.assertEqual(outsider.get(url).json()['messages'], [])

    @patch('Dsupport.answers.urlopen')
    def test_ai_answer_uses_only_public_guidance(self, provider):
        cache_key = 'dsupport:guide:v1:test-model:supercell'
        cache.delete(cache_key)
        self.addCleanup(cache.delete, cache_key)
        provider.return_value = io.BytesIO(json.dumps({
            'status': 'completed', 'output': [
                {'type': 'message', 'content': [{'type': 'output_text', 'text': 'تنظیمات بازی را بررسی کنید.'}]},
            ],
        }).encode())
        body = 'ایمیل سوپرسل آیدی را کجا پیدا کنم؟'
        with self.settings(SUPPORT_OPENAI_API_KEY='test-key', SUPPORT_OPENAI_MODEL='test-model'):
            self.client.post(self.list_url, {'subject': 'راهنمای حساب', 'body': body})
        request = provider.call_args.args[0]
        payload = json.loads(request.data)
        self.assertNotIn(body, payload['input'])
        self.assertFalse(payload['store'])
        ticket = Ticket.objects.get()
        self.assertEqual(ticket.replies.last().kind, TicketMessage.Kind.ASSISTANT)
        self.assertEqual(ticket.status, Ticket.Status.ANSWERED)
