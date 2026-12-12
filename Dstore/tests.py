from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from Dorder.models import OrderItem

from .models import Category, Product


class PubgStoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(name='PUBG', slug='pubg-mobile')
        cls.player = get_user_model().objects.create_user(username='pubg-player')
        cls.pack = Product.objects.create(
            category=category, title='325 UC', slug='pubg-uc-325', product_type='currency', price=42000,
        )
        cls.gift = Product.objects.create(
            category=category, title='UC Gift', slug='uc-gift', product_type='gift_card', price=1,
        )

    def test_reference_catalog_uses_local_price_and_omits_gift_cards(self):
        catalog = reverse('Dstore:category_detail', args=['pubg-mobile'])
        response = self.client.get(catalog, {'view': 'compare', 'q': '۳۲۵'})
        self.assertTemplateUsed(response, 'Dstore/pubg_store.html')
        entries = {entry['amount']: entry for entry in response.context['catalogue']}
        self.assertEqual(set(entries), {30, 40, 60, 120, 180, 325, 660, 1800, 3850, 8100, 10800, 10920})
        self.assertEqual(entries[325]['product'], self.pack)
        self.assertFalse(entries[60]['search_match'])
        self.assertTrue(entries[30]['unavailable'])
        self.assertNotContains(response, self.gift.slug)
        preview = reverse('Dstore:pubg_preview', args=[325])
        self.assertRedirects(self.client.get(preview), reverse('Dstore:product_detail', args=[self.pack.slug]))

    def test_pack_order_stores_player_details_and_rejects_gift_cards(self):
        self.client.force_login(self.player)
        detail = reverse('Dstore:product_detail', args=[self.pack.slug])
        self.assertContains(self.client.get(detail), 'name="player_name"')
        add = reverse('Dorder:add_pubg_to_cart')
        cart = reverse('Dorder:cart_detail')
        data = {'product_id': self.pack.pk, 'quantity': '2', 'player_uid': '۱۲۳۴۵', 'player_name': 'Ice Pilot'}
        self.assertEqual(self.client.post(add, {**data, 'player_uid': 'invalid'}).status_code, 400)
        self.assertEqual(self.client.post(add, {**data, 'product_id': [self.pack.pk, self.gift.pk]}).status_code, 404)
        self.assertFalse(OrderItem.objects.exists())
        self.assertRedirects(self.client.post(add, {**data, 'next': detail}), detail)
        item = OrderItem.objects.get()
        self.assertEqual((item.player_uid, item.player_name, item.quantity), ('12345', 'Ice Pilot', 2))
        self.assertContains(self.client.get(cart), 'Ice Pilot')
        self.assertContains(self.client.get(reverse('Dorder:checkout', args=[item.order_id])), 'Ice Pilot')
        profile = self.client.get(reverse('Daccount:profile'), {'shop': 'pubg-mobile'})
        catalog = reverse('Dstore:category_detail', args=['pubg-mobile'])
        self.assertContains(profile, f'href="{catalog}#pubg-products"')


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
        origin = reverse('Dstore:category_detail', args=[self.category.slug]) + '?q=Active'
        self.assertContains(self.client.get(origin), f'name="next" value="{origin}"')
        add = reverse('Dorder:add_to_cart', args=[self.active_product.pk])
        self.assertRedirects(self.client.post(add, {'next': origin}), origin)
        item = OrderItem.objects.get(order__user=self.customer, product=self.active_product)
        self.assertEqual(item.price, 1)

    def test_cart_add_rejects_external_return_url(self):
        self.client.force_login(self.customer)
        add = reverse('Dorder:add_to_cart', args=[self.active_product.pk])
        self.assertRedirects(self.client.post(add, {'next': '//example.com/'}), reverse('Dorder:cart_detail'))


class FireStoreTests(TestCase):
    def test_reference_catalog_shows_only_seeded_products_and_resolves_art(self):
        Product.objects.create(
            category=Category.objects.get(slug='free-fire'), title='محصول دیگر',
            slug='fire-other', product_type='currency', price=1,
        )
        response = self.client.get(reverse('Dstore:category_detail', args=['free-fire']))
        self.assertTemplateUsed(response, 'Dstore/fire_store.html')
        self.assertContains(response, 'masthead-pink')
        self.assertContains(response, 'data-cod-card', count=22)
        self.assertNotContains(response, 'fire-other')
        for tile in range(1, 5):
            path = f'Dstore/art/fire-diamonds-{tile}.webp'
            self.assertContains(response, f'/static/{path}')
            self.assertIsNotNone(finders.find(path))
        for slug in ('fire-diamonds-4840', 'fire-weekly', 'fire-level-up-5', 'fire-gift-2200'):
            preview = reverse('Dstore:fire_preview', args=[slug])
            detail = reverse('Dstore:product_detail', args=[slug])
            self.assertContains(response, detail)
            self.assertRedirects(self.client.get(preview), detail)

    def test_active_gift_code_can_use_legacy_category_without_player_uid(self):
        category = Category.objects.create(name='Free Fire', slug='free-fire-mobile')
        product = Product.objects.get(slug='fire-gift-100')
        product.category = category
        product.save(update_fields=['category'])
        page = self.client.get(reverse('Dstore:category_detail', args=['free-fire']))
        detail = reverse('Dstore:product_detail', args=[product.slug])
        self.assertContains(page, detail)
        self.assertNotContains(self.client.get(detail), 'name="player_uid"')
        self.client.force_login(get_user_model().objects.create_user(username='fire-gift-buyer'))
        self.assertRedirects(
            self.client.post(reverse('Dorder:add_fire_to_cart'), {'product_id': product.pk}),
            reverse('Dorder:cart_detail'),
        )
        self.assertEqual(OrderItem.objects.get().player_uid, '')

    def test_mixed_order_requires_and_keeps_uid_for_top_up_only(self):
        pack = Product.objects.get(slug='fire-diamonds-110')
        gift = Product.objects.get(slug='fire-gift-100')
        self.client.force_login(get_user_model().objects.create_user(username='fire-player'))
        self.assertContains(self.client.get(reverse('Dstore:product_detail', args=[pack.slug])), 'name="player_uid"')
        add = reverse('Dorder:add_fire_to_cart')
        home = self.client.get(reverse('Dpages:home'), {'game': 'free-fire', 'pack': pack.pk})
        self.assertContains(home, f'action="{add}"')
        self.assertContains(home, 'name="player_uid"')
        data = {'product_id': [pack.pk, gift.pk], 'quantity': '2'}
        self.assertEqual(self.client.post(add, data).status_code, 400)
        self.assertFalse(OrderItem.objects.exists())
        self.assertRedirects(self.client.post(add, {**data, 'player_uid': '۱۲۳۴۵'}), reverse('Dorder:cart_detail'))
        self.assertEqual(OrderItem.objects.get(product=pack).player_uid, '12345')
        self.assertEqual(OrderItem.objects.get(product=gift).player_uid, '')

    def test_deactivated_product_returns_to_preview(self):
        slug = 'fire-diamonds-110'
        Product.objects.filter(slug=slug).update(is_active=False)
        response = self.client.get(reverse('Dstore:fire_preview', args=[slug]))
        self.assertContains(response, 'type="button" disabled')


class RoyaleStoreTests(TestCase):
    def test_catalogue_searches_offer_variants_and_uses_their_active_prices(self):
        slug = 'royale-emotes'
        variant = Product.objects.create(
            category=Category.objects.get(slug='clash-royale'), title='بچه اژدها',
            slug=f'{slug}-baby-dragon', product_type='special_offer', price=1200000,
        )
        catalog = reverse('Dstore:category_detail', args=['clash-royale-mobile'])
        response = self.client.get(catalog, {'q': 'بچه اژدها', 'view': 'compare'})
        self.assertTemplateUsed(response, 'Dstore/royale_store.html')
        self.assertTrue(response.context['has_matches'])
        self.assertContains(response, 'data-starting-price="1200000"')
        self.assertContains(response, 'data-cod-card', count=13)

        options = self.client.get(reverse('Dstore:royale_preview', args=[slug]))
        detail = reverse('Dstore:product_detail', args=[variant.slug])
        self.assertContains(options, detail)
        self.assertContains(options, 'قیمت ثبت نشده')
        self.assertContains(self.client.get(detail), 'name="supercell_email"')

    def test_pair_order_keeps_each_recipient_and_carries_email_into_checkout(self):
        self.client.force_login(get_user_model().objects.create_user(username='royale-player'))
        gem = Product.objects.get(slug='royale-gems-80')
        royal_pass = Product.objects.get(slug='royale-diamond-pass')
        add = reverse('Dorder:add_royale_to_cart')
        cart = reverse('Dorder:cart_detail')
        data = {'product_id': [gem.pk, royal_pass.pk], 'quantity': '2'}
        self.assertEqual(self.client.post(add, data).status_code, 400)
        self.assertEqual(self.client.post(add, {**data, 'supercell_email': 'invalid'}).status_code, 400)
        self.assertFalse(OrderItem.objects.exists())

        home = self.client.get(reverse('Dpages:home'), {'game': 'clash-royale', 'pack': gem.pk})
        self.assertContains(home, f'action="{add}"')
        self.assertContains(home, 'name="supercell_email"')
        self.assertRedirects(
            self.client.post(reverse('Dorder:add_to_cart', args=[gem.pk])),
            reverse('Dstore:product_detail', args=[gem.slug]),
        )

        for email in ('one@EXAMPLE.com', 'one@example.com', 'two@example.com'):
            self.assertRedirects(self.client.post(add, {**data, 'supercell_email': email}), cart)
        self.assertEqual(OrderItem.objects.count(), 4)
        self.assertEqual(OrderItem.objects.get(product=gem, supercell_email='one@example.com').quantity, 4)
        self.assertContains(self.client.get(cart), 'two@example.com')

        recipient = OrderItem.objects.get(product=gem, supercell_email='two@example.com')
        checkout = reverse('Dorder:checkout', args=[recipient.order_id])
        review = self.client.get(checkout)
        self.assertContains(review, 'one@example.com')
        token = {'review_token': review.context['review_token']}
        OrderItem.objects.filter(pk=recipient.pk).update(supercell_email='')
        self.assertFalse(self.client.get(checkout).context['can_submit'])
        self.assertEqual(self.client.post(checkout, token).status_code, 409)
        OrderItem.objects.filter(pk=recipient.pk).update(supercell_email='two@example.com')
        self.assertRedirects(self.client.post(checkout, token), checkout)


class ClansStoreTests(TestCase):
    def test_category_displays_reference_catalogue_and_alias_products(self):
        from .clans_catalog import CLANS_FEATURED_SKINS, CLANS_GEMS, CLANS_OFFERS

        category = Category.objects.create(name='Clans', slug='coc')
        Product.objects.create(
            category=category, title='Local offer', slug='local-clans-offer',
            product_type='special_offer', price=100,
        )
        response = self.client.get(reverse('Dstore:category_detail', args=['clash-of-clans']))
        self.assertContains(response, 'Local offer')
        self.assertContains(response, reverse('Dstore:clans_skins'))
        self.assertTemplateUsed(response, 'Dstore/clans_store.html')
        self.assertContains(response, 'Titan King')
        for amount in CLANS_GEMS:
            url = reverse('Dstore:clans_gem', args=[amount])
            self.assertContains(response, url)
            self.assertTemplateUsed(self.client.get(url, follow=True), 'Dstore/clans_detail.html')
        for slug in CLANS_FEATURED_SKINS:
            self.assertContains(response, reverse('Dstore:clans_skin', args=[slug]))
        for slug in CLANS_OFFERS:
            url = reverse('Dstore:clans_offer', args=[slug])
            self.assertContains(response, url)
            self.assertTemplateUsed(self.client.get(url), 'Dstore/clans_detail.html')
        self.assertEqual(self.client.get(reverse('Dstore:clans_gem', args=[81])).status_code, 404)

    def test_skin_gallery_and_detail_show_the_same_image_and_name(self):
        from .clans_catalog import CLANS_SKINS

        gallery_url = reverse('Dstore:clans_skins')
        legacy = self.client.get(reverse('Dstore:category_detail', args=['clash-of-clans']), {'tab': 'skins'})
        self.assertRedirects(legacy, gallery_url)
        gallery = self.client.get(gallery_url)
        self.assertNotContains(gallery, '/art/clans-skins/')
        self.assertNotContains(gallery, 'قیمت ثبت نشده')
        self.assertNotContains(gallery, 'تصویر پوسته هنوز آماده نیست')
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
        product = Product.objects.get(slug='clans-skin-titan-king')
        product.price = 12000
        product.save(update_fields=['price'])
        detail = reverse('Dstore:clans_skin', args=['titan-king'])
        self.assertRedirects(self.client.get(reverse('Dstore:product_detail', args=[product.slug])), detail)
        self.assertContains(self.client.get(detail), '12,000')
