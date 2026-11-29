from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from Dstore.models import Category, Product

from .models import Order, OrderItem


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username='shopper')
        cls.other_user = get_user_model().objects.create_user(username='other-shopper')
        cls.category = Category.objects.create(name='Free Fire', slug='free-fire')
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
