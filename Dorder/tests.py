from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.contrib.messages.storage.fallback import FallbackStorage
from django.db import IntegrityError, connections, transaction
from django.db.models import ProtectedError
from django.test import Client, RequestFactory, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from Dstore.models import Category, Product

from .models import Order, OrderItem
from .views import add_to_cart_view


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username='shopper')
        cls.other_user = get_user_model().objects.create_user(username='other-shopper')
        cls.category = Category.objects.create(name='Shop category', slug='shop-category')
        cls.product = Product.objects.create(
            category=cls.category, title='Diamonds', slug='diamonds',
            product_type='currency', price=120,
        )

    def setUp(self):
        self.client.force_login(self.user)
        self.add_url = reverse('Dorder:add_to_cart', args=[self.product.pk])
        self.cart_url = reverse('Dorder:cart_detail')
        self.category_url = reverse('Dstore:category_detail', args=[self.category.slug])

    def make_item(self, user, status='cart'):
        order = Order.objects.create(user=user, status=status)
        return OrderItem.objects.create(order=order, product=self.product, price=self.product.price)

    def test_add_increments_quantity_and_uses_saved_price(self):
        self.assertRedirects(self.client.post(self.add_url), self.cart_url)
        Product.objects.filter(pk=self.product.pk).update(price=150)
        self.assertRedirects(self.client.post(self.add_url), self.cart_url)

        order = Order.objects.get(user=self.user, status='cart')
        item = order.items.get()
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.price, 120)
        self.assertEqual(order.get_total_price(), 240)

    def test_inactive_product_cannot_be_added(self):
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        self.assertEqual(self.client.post(self.add_url).status_code, 404)
        self.assertFalse(Order.objects.filter(user=self.user).exists())

    def test_clans_home_calculator_submits_selected_quantity_and_recipient(self):
        product = Product.objects.get(slug='clans-gems-80')
        response = self.client.get('/', {'game': 'clash-of-clans', 'pack': product.pk})
        add_url = reverse('Dorder:add_clans_to_cart')
        self.assertContains(response, f'data-unit-price="{product.price}"')
        self.assertContains(response, f'action="{add_url}"')
        self.assertContains(response, 'name="supercell_email"')
        data = {'product_id': product.pk, 'supercell_email': 'player@EXAMPLE.COM'}
        self.assertRedirects(self.client.post(add_url, {**data, 'quantity': 3}), self.cart_url)
        self.assertRedirects(self.client.post(add_url, {**data, 'quantity': 2}), self.cart_url)
        self.assertEqual(self.client.post(add_url, {**data, 'quantity': 100}).status_code, 400)
        self.assertEqual(self.client.post(add_url, {'product_id': product.pk}).status_code, 400)
        self.assertRedirects(
            self.client.post(reverse('Dorder:add_to_cart', args=[product.pk])),
            reverse('Dstore:product_detail', args=[product.slug]),
        )
        item = OrderItem.objects.get()
        self.assertEqual(item.quantity, 5)
        self.assertEqual(item.supercell_email, 'player@example.com')
        review = self.client.get(reverse('Dorder:checkout', args=[item.order_id]))
        self.assertTrue(review.context['can_submit'])
        self.assertContains(review, 'player@example.com')

    def test_remove_only_from_current_users_open_cart(self):
        own_item = self.make_item(self.user)
        other_item = self.make_item(self.other_user)
        closed_item = self.make_item(self.user, status='completed')
        for item in (other_item, closed_item):
            url = reverse('Dorder:remove_from_cart', args=[item.pk])
            self.assertEqual(self.client.post(url).status_code, 404)
            self.assertTrue(OrderItem.objects.filter(pk=item.pk).exists())

        url = reverse('Dorder:remove_from_cart', args=[own_item.pk])
        self.assertRedirects(self.client.post(url), self.cart_url)
        self.assertFalse(OrderItem.objects.filter(pk=own_item.pk).exists())

    def test_cart_forms_require_post_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        item = self.make_item(self.user)
        remove_url = reverse('Dorder:remove_from_cart', args=[item.pk])
        for page, action in ((self.category_url, self.add_url), (self.cart_url, remove_url)):
            response = client.get(page)
            self.assertContains(response, f'action="{action}" method="post"')
            self.assertContains(response, 'name="csrfmiddlewaretoken"')
            self.assertEqual(client.get(action).status_code, 405)
            self.assertEqual(client.post(action).status_code, 403)
        self.assertEqual(OrderItem.objects.get(pk=item.pk).quantity, 1)

        data = {'csrfmiddlewaretoken': client.cookies['csrftoken'].value}
        self.assertRedirects(client.post(self.add_url, data), self.cart_url)
        self.assertEqual(OrderItem.objects.get(pk=item.pk).quantity, 2)
        self.assertRedirects(client.post(remove_url, data), self.cart_url)
        self.assertFalse(OrderItem.objects.filter(pk=item.pk).exists())

    def test_guest_returns_to_product_category_after_login(self):
        self.client.logout()
        login_url = reverse('Daccount:login')
        response = self.client.get(self.category_url)
        self.assertContains(response, f'href="{login_url}?next={self.category_url}"')
        self.assertNotContains(response, f'action="{self.add_url}"')

    def test_database_allows_only_one_open_cart_per_user(self):
        self.make_item(self.user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Order.objects.create(user=self.user, status='cart')
        Order.objects.create(user=self.user, status='completed')
        Order.objects.create(user=self.user, status='completed')
        self.assertEqual(Order.objects.filter(user=self.user, status='completed').count(), 2)

    def test_database_allows_only_one_line_per_product_in_an_order(self):
        item = self.make_item(self.user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            OrderItem.objects.create(order=item.order, product=self.product, price=self.product.price)
        self.make_item(self.other_user)

    def test_order_product_cannot_be_deleted_directly_or_through_category(self):
        item = self.make_item(self.user, status='completed')
        for record in (self.product, self.category):
            with self.assertRaises(ProtectedError):
                record.delete()

        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        item.refresh_from_db()
        self.assertFalse(item.product.is_active)
        self.assertEqual(item.order.get_total_price(), 120)

    def test_cart_links_back_to_store(self):
        store_url = reverse('Dstore:store_home')
        self.assertContains(self.client.get(self.cart_url), f'href="{store_url}"')

    @override_settings(DEBUG=True, PAYMENT_SANDBOX_ENABLED=True)
    def test_cart_quantity_to_sandbox_receipt(self):
        item = self.make_item(self.user)
        quantity_url = reverse('Dorder:update_cart_quantity', args=[item.pk])
        checkout_url = reverse('Dorder:checkout', args=[item.order_id])
        sandbox_url = reverse('Dorder:sandbox_payment', args=[item.order_id])

        self.assertEqual(self.client.get(quantity_url).status_code, 405)
        self.assertEqual(self.client.post(quantity_url, {'quantity': 100}).status_code, 400)
        self.assertEqual(self.client.get(sandbox_url).status_code, 404)
        self.assertRedirects(self.client.post(quantity_url, {'quantity': 3}), self.cart_url)
        review = self.client.get(checkout_url)
        self.assertEqual(review.context['total'], 360)
        self.client.post(checkout_url, {'review_token': review.context['review_token']})
        self.assertContains(self.client.get(checkout_url), sandbox_url)

        page = self.client.get(sandbox_url)
        self.assertEqual(page.context['amount'], 360)
        token = page.context['payment_token']
        for outcome in ('cancel', 'failure', 'success'):
            self.client.post(sandbox_url, {'outcome': outcome, 'payment_token': 'invalid'})
            self.assertEqual(Order.objects.get(pk=item.order_id).status, 'pending')

        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(sandbox_url).status_code, 404)
        self.assertEqual(self.client.post(sandbox_url, {'outcome': 'success', 'payment_token': token}).status_code, 404)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(quantity_url, {'quantity': 2}).status_code, 404)
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        self.assertEqual(csrf_client.post(sandbox_url, {'outcome': 'success', 'payment_token': token}).status_code, 403)

        with self.settings(DEBUG=False):
            self.assertEqual(self.client.get(sandbox_url).status_code, 404)

        data = {'outcome': 'success', 'payment_token': token}
        self.assertRedirects(self.client.post(sandbox_url, data), sandbox_url)
        order = Order.objects.get(pk=item.order_id)
        self.assertEqual(order.status, 'sandbox_paid')
        self.assertIsNotNone(order.sandbox_reference)
        self.assertContains(self.client.get(sandbox_url), str(order.sandbox_reference))
        self.assertRedirects(self.client.post(sandbox_url, data), sandbox_url)
        self.assertEqual(Order.objects.get(pk=order.pk).sandbox_reference, order.sandbox_reference)

    def test_checkout_reviews_current_price_and_registers_same_order_once(self):
        item = self.make_item(self.user)
        url = reverse('Dorder:checkout', args=[item.order_id])
        self.assertContains(self.client.get(self.cart_url), f'href="{url}"')
        Product.objects.filter(pk=self.product.pk).update(price=150)
        review = self.client.get(url)
        self.assertEqual(review.context['total'], 150)
        self.assertContains(review, 'قیمت ثبت‌شده در سبد')
        data = {'review_token': review.context['review_token']}
        for _ in range(2):
            self.assertRedirects(self.client.post(url, data), url)
        item.refresh_from_db()
        self.assertEqual(item.order.status, 'pending')
        self.assertEqual(item.price, 150)
        self.assertEqual(item.quantity, 1)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)
        self.assertContains(self.client.get(url), 'در انتظار پرداخت')

    def test_checkout_requires_fresh_review_after_price_or_quantity_change(self):
        item = self.make_item(self.user)
        url = reverse('Dorder:checkout', args=[item.order_id])
        review = self.client.get(url)
        Product.objects.filter(pk=self.product.pk).update(price=160)
        changed = self.client.post(url, {'review_token': review.context['review_token']})
        self.assertEqual(changed.status_code, 409)
        self.assertEqual(changed.context['total'], 160)

        OrderItem.objects.filter(pk=item.pk).update(quantity=2)
        changed = self.client.post(url, {'review_token': changed.context['review_token']})
        self.assertEqual(changed.status_code, 409)
        self.assertEqual(changed.context['total'], 320)
        item.refresh_from_db()
        self.assertEqual(item.order.status, 'cart')
        self.assertEqual(item.price, 120)

        self.assertRedirects(self.client.post(url, {'review_token': changed.context['review_token']}), url)
        item.refresh_from_db()
        self.assertEqual(item.order.status, 'pending')
        self.assertEqual(item.get_cost(), 320)

    def test_checkout_rejects_deactivated_product_or_empty_cart(self):
        item = self.make_item(self.user)
        url = reverse('Dorder:checkout', args=[item.order_id])
        data = {'review_token': self.client.get(url).context['review_token']}
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        for empty in (False, True):
            if empty:
                item.delete()
            response = self.client.post(url, data)
            self.assertEqual(response.status_code, 409)
            self.assertFalse(response.context['can_submit'])
        self.assertEqual(Order.objects.get(pk=item.order_id).status, 'cart')

    def test_checkout_requires_valid_review_and_csrf_from_owner(self):
        own = self.make_item(self.user)
        other = self.make_item(self.other_user)
        url = reverse('Dorder:checkout', args=[own.order_id])
        foreign_url = reverse('Dorder:checkout', args=[other.order_id])
        self.assertEqual(self.client.get(foreign_url).status_code, 404)
        self.assertEqual(self.client.post(foreign_url).status_code, 404)
        self.assertEqual(self.client.post(url, {'review_token': 'invalid'}).status_code, 409)

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        review = client.get(url)
        self.assertEqual(client.post(url, {'review_token': review.context['review_token']}).status_code, 403)
        self.assertEqual(Order.objects.get(pk=own.order_id).status, 'cart')


class ConcurrentCartTests(TransactionTestCase):
    def test_two_adds_create_one_cart_and_one_line_with_quantity_two(self):
        user = get_user_model().objects.create_user(username='concurrent-shopper')
        category = Category.objects.create(name='Test category', slug='concurrent-category')
        product = Product.objects.create(
            category=category, title='Diamonds', slug='concurrent-diamonds',
            product_type='currency', price=120,
        )
        url = reverse('Dorder:add_to_cart', args=[product.pk])
        start = Barrier(2, timeout=5)

        def add_product():
            try:
                request = RequestFactory().post(url)
                request.user = user
                request.session = {}
                request._messages = FallbackStorage(request)
                start.wait()
                return add_to_cart_view(request, product.pk).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            requests = [executor.submit(add_product) for _ in range(2)]
            self.assertEqual([request.result(timeout=15) for request in requests], [302, 302])

        order = Order.objects.get(user=user, status='cart')
        item = order.items.get(product=product)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(order.get_total_price(), 240)
