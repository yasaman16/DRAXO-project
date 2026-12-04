from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from Dorder.models import OrderItem

from .models import Category, Product


class ProductTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username='catalog-admin')
        cls.customer = get_user_model().objects.create_user(username='catalog-customer')
        cls.category = Category.objects.create(name='Test category', slug='test-category')
        cls.active_product = Product.objects.create(
            category=cls.category, title='Active Test Product', slug='active-test-product',
            product_type='currency', price=1,
        )
        cls.inactive_product = Product.objects.create(
            category=cls.category, title='Hidden Test Product', slug='hidden-test-product',
            product_type='currency', price=20, is_active=False,
        )

    def test_admin_rejects_prices_below_one_toman(self):
        self.client.force_login(self.admin)
        url = reverse('admin:Dstore_product_add')
        for price in (0, -1):
            with self.subTest(price=price):
                response = self.client.post(url, {
                    'category': self.category.pk,
                    'title': 'Invalid price',
                    'slug': 'invalid-price',
                    'product_type': 'currency',
                    'price': price,
                    'is_active': 'on',
                })
                self.assertFormError(
                    response.context['adminform'].form,
                    'price', 'قیمت باید حداقل ۱ تومان باشد.',
                )
        self.assertFalse(Product.objects.filter(slug='invalid-price').exists())

    def test_database_rejects_nonpositive_prices(self):
        for price in (0, -1):
            with self.subTest(price=price):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    Product.objects.filter(pk=self.active_product.pk).update(price=price)
        self.active_product.refresh_from_db()
        self.assertEqual(self.active_product.price, 1)

    def test_store_only_lists_active_products(self):
        response = self.client.get(reverse('Dstore:category_detail', args=[self.category.slug]))
        self.assertContains(response, self.active_product.title)
        self.assertNotContains(response, self.inactive_product.title)

    def test_active_product_at_minimum_price_can_be_added(self):
        self.client.force_login(self.customer)
        response = self.client.post(reverse('Dorder:add_to_cart', args=[self.active_product.pk]))
        self.assertRedirects(response, reverse('Dorder:cart_detail'))
        item = OrderItem.objects.get(order__user=self.customer, product=self.active_product)
        self.assertEqual(item.price, 1)


class FireStoreTests(TestCase):
    def test_reference_catalog_links_to_previews_without_prices(self):
        response = self.client.get(reverse('Dstore:category_detail', args=['free-fire']))
        self.assertContains(response, 'shop-product--fire', count=22)
        for character in ('kelly', 'rin', 'nero'):
            path = f'Dstore/art/fire-{character}.png'
            self.assertContains(response, f'/static/{path}')
            self.assertIsNotNone(finders.find(path))
        self.assertIsNotNone(finders.find('Dstore/art/fire-product-frame.png'))
        for slug in ('fire-diamonds-4840', 'fire-weekly', 'fire-level-up-5', 'fire-gift-2200'):
            url = reverse('Dstore:fire_preview', args=[slug])
            self.assertContains(response, url)
            self.assertContains(self.client.get(url), 'type="button" disabled')

    def test_active_gift_code_replaces_preview(self):
        category = Category.objects.create(name='Free Fire', slug='free-fire-mobile')
        product = Product.objects.create(
            category=category, title='کد گیفت فروشگاه', slug='fire-gift-100',
            product_type='gift_card', price=100,
        )
        page = self.client.get(reverse('Dstore:category_detail', args=['free-fire']))
        detail = reverse('Dstore:product_detail', args=[product.slug])
        preview = reverse('Dstore:fire_preview', args=[product.slug])
        self.assertContains(page, detail)
        self.assertNotContains(page, preview)
        self.assertRedirects(self.client.get(preview), detail)


class ClansStoreTests(TestCase):
    def test_category_displays_gems_and_links_to_hero_skins(self):
        from .clans_catalog import CLANS_GEMS

        category = Category.objects.create(name='Clans', slug='coc')
        Product.objects.create(
            category=category, title='Excluded offer', slug='excluded-offer',
            product_type='special_offer', price=100,
        )
        response = self.client.get(reverse('Dstore:category_detail', args=['clash-of-clans']))
        self.assertNotContains(response, 'Excluded offer')
        self.assertContains(response, reverse('Dstore:clans_skins'))
        self.assertContains(response, 'clans-store-frame.webp')
        self.assertContains(response, 'Titan King')
        for amount in CLANS_GEMS:
            url = reverse('Dstore:clans_gem', args=[amount])
            self.assertContains(response, url)
            self.assertContains(self.client.get(url), 'shop-clans-gem')
        self.assertEqual(self.client.get(reverse('Dstore:clans_gem', args=[81])).status_code, 404)

    def test_skin_gallery_and_detail_show_the_same_image_and_name(self):
        from .clans_catalog import CLANS_SKINS

        gallery_url = reverse('Dstore:clans_skins')
        legacy = self.client.get(reverse('Dstore:category_detail', args=['clash-of-clans']), {'tab': 'skins'})
        self.assertRedirects(legacy, gallery_url)
        gallery = self.client.get(gallery_url)
        self.assertNotContains(gallery, '/art/clans-skins/')
        for slug, skin in CLANS_SKINS.items():
            self.assertContains(gallery, skin['title'])
            detail = self.client.get(reverse('Dstore:clans_skin', args=[slug]))
            if path := skin.get('art'):
                self.assertIsNotNone(finders.find(path))
                self.assertContains(gallery, path)
                self.assertContains(detail, path)
            else:
                self.assertContains(detail, 'تصویر پوسته هنوز آماده نیست')
            self.assertContains(detail, skin['title'])
        self.assertEqual(self.client.get(reverse('Dstore:clans_skin', args=['missing-skin'])).status_code, 404)

    def test_published_skin_uses_local_price(self):
        category = Category.objects.create(name='Clans', slug='clash-of-clans')
        product = Product.objects.create(
            category=category, title='Titan King', slug='clans-skin-titan-king',
            product_type='skin', price=12000,
        )
        detail = reverse('Dstore:clans_skin', args=['titan-king'])
        self.assertRedirects(self.client.get(reverse('Dstore:product_detail', args=[product.slug])), detail)
        self.assertContains(self.client.get(detail), '12,000')
