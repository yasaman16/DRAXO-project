
import re
from sqlite3 import SQLITE_BUSY, SQLITE_LOCKED
from time import sleep

from django.contrib import messages
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import ValidationError
from django.forms import EmailField
from django.db import OperationalError, connection, transaction
from django.db.models import F
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from Dstore.clans_catalog import CLANS_PRODUCT_TYPES, CLANS_SLUGS
from Dstore.cod_catalog import COD_SLUGS
from Dstore.fire_catalog import FIRE_SLUGS
from Dstore.models import Product
from Dstore.pubg_catalog import PUBG_SLUGS
from Dstore.royale_catalog import ROYALE_SLUGS

from .models import Order, OrderItem

ROYALE_PRODUCT_TYPES = ('currency', 'battle_pass', 'special_offer')


def requires_supercell_email(product):
    return (
        product.category.slug in ROYALE_SLUGS and product.product_type in ROYALE_PRODUCT_TYPES
        or product.category.slug in CLANS_SLUGS and product.product_type in CLANS_PRODUCT_TYPES
    )


def run_cart_write(operation):
    for attempt in range(5):
        try:
            with transaction.atomic():
                return operation()
        except OperationalError as exc:
            # SQLite can reject a read-to-write upgrade while another request writes.
            error_code = getattr(exc.__cause__, 'sqlite_errorcode', 0)
            if connection.vendor != 'sqlite' or error_code & 0xff not in (SQLITE_BUSY, SQLITE_LOCKED) or attempt == 4:
                raise
            sleep(.01 * 2**attempt)


@login_required
@require_POST
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product.objects.select_related('category'), id=product_id, is_active=True)
    if (product.category.slug in PUBG_SLUGS and product.product_type == 'currency'
            or product.category.slug in FIRE_SLUGS and product.product_type in ('currency', 'battle_pass', 'special_offer')
            or requires_supercell_email(product)):
        return redirect('Dstore:product_detail', product.slug)
    quantity = cart_quantity(request)
    if not quantity:
        return HttpResponseBadRequest('تعداد بسته باید بین ۱ و ۹۹ باشد.')

    run_cart_write(lambda: add_cart_items(request.user, [product], quantity))
    messages.success(request, f"محصول '{product.title}' به سبد خرید اضافه شد.")
    return redirect_after_cart_add(request)


def redirect_after_cart_add(request):
    return_url = request.POST.get('next', '')
    if return_url.startswith('/') and url_has_allowed_host_and_scheme(return_url, allowed_hosts=set()):
        return redirect(return_url)
    return redirect('Dorder:cart_detail')


def cart_quantity(request):
    try:
        quantity = int(request.POST.get('quantity', '1'))
    except ValueError:
        return None
    return quantity if 1 <= quantity <= 99 else None


def add_cart_items(user, products, quantity, player_uid='', player_name='', *, supercell_email=''):
    order, _ = Order.objects.select_for_update().get_or_create(user=user, status='cart')
    for product in products:
        order_item, created = OrderItem.objects.get_or_create(
            order=order, product=product, player_uid=player_uid, supercell_email=supercell_email,
            defaults={'price': product.price, 'quantity': quantity, 'player_name': player_name},
        )
        if not created:
            changes = {'quantity': F('quantity') + quantity}
            if player_name:
                changes['player_name'] = player_name
            OrderItem.objects.filter(pk=order_item.pk).update(**changes)


@login_required
@require_POST
def add_cod_to_cart_view(request):
    return add_player_packages(request, COD_SLUGS, ('currency', 'battle_pass', 'special_offer'))


@login_required
@require_POST
def add_pubg_to_cart_view(request):
    player_name = request.POST.get('player_name', '').strip()
    if len(player_name) > 80:
        return HttpResponseBadRequest('نام داخل بازی حداکثر ۸۰ نویسه است.')
    return add_player_packages(request, PUBG_SLUGS, ('currency',), player_name=player_name)


@login_required
@require_POST
def add_fire_to_cart_view(request):
    return add_player_packages(request, FIRE_SLUGS, ('currency', 'battle_pass', 'special_offer', 'gift_card'))


@login_required
@require_POST
def add_royale_to_cart_view(request):
    return add_supercell_packages(request, ROYALE_SLUGS, ROYALE_PRODUCT_TYPES)


@login_required
@require_POST
def add_clans_to_cart_view(request):
    return add_supercell_packages(request, CLANS_SLUGS, CLANS_PRODUCT_TYPES)


def add_supercell_packages(request, category_slugs, product_types):
    try:
        email = EmailField(max_length=254).clean(request.POST.get('supercell_email', ''))
    except ValidationError:
        return HttpResponseBadRequest('ایمیل معتبر سوپرسل آیدی را وارد کنید.')
    address, domain = email.rsplit('@', 1)
    return add_player_packages(
        request, category_slugs, product_types, supercell_email=f'{address}@{domain.lower()}',
    )


def add_player_packages(request, category_slugs, product_types, *, player_name='', supercell_email=''):
    quantity = cart_quantity(request)
    require_uid = not supercell_email
    player_uid = request.POST.get('player_uid', '').strip().translate(
        str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789'),
    )
    product_ids = request.POST.getlist('product_id')
    validate_uid = require_uid and (bool(player_uid) or 'gift_card' not in product_types)
    if (not quantity or (validate_uid and not re.fullmatch(r'[0-9]{1,24}', player_uid))
            or not 1 <= len(product_ids) <= 2 or len(set(product_ids)) != len(product_ids)
            or not all(re.fullmatch(r'[1-9][0-9]{0,17}', value) for value in product_ids)):
        error = 'بسته، تعداد و شناسهٔ عددی بازیکن را بررسی کنید.' if require_uid else 'بسته و تعداد را بررسی کنید.'
        return HttpResponseBadRequest(error)

    def add_products():
        products = list(Product.objects.select_for_update().filter(
            id__in=product_ids, category__slug__in=category_slugs, is_active=True,
            product_type__in=product_types,
        ).order_by('pk'))
        if len(products) != len(product_ids):
            raise Http404
        if not require_uid:
            add_cart_items(request.user, products, quantity, supercell_email=supercell_email)
            return
        player_products = [product for product in products if product.product_type != 'gift_card']
        if player_products and not player_uid:
            return HttpResponseBadRequest('شناسهٔ عددی بازیکن را وارد کنید.')
        if player_products:
            add_cart_items(request.user, player_products, quantity, player_uid, player_name)
        gift_codes = [product for product in products if product.product_type == 'gift_card']
        if gift_codes:
            add_cart_items(request.user, gift_codes, quantity)

    error = run_cart_write(add_products)
    if error is not None:
        return error
    messages.success(request, 'بستهٔ انتخابی به سبد خرید اضافه شد.' if len(product_ids) == 1
                     else 'هر دو بسته به سبد خرید اضافه شدند.')
    return redirect_after_cart_add(request)

@login_required
def cart_detail_view(request):
    order = Order.objects.filter(user=request.user, status='cart').prefetch_related('items__product__category').first()
    items = list(order.items.all()) if order else []
    missing_recipient_ids = missing_supercell_recipient_ids(items)
    return render(request, 'Dorder/cart.html', {
        'order': order,
        'items': items,
        'missing_recipient_ids': missing_recipient_ids,
        'can_checkout': bool(items) and not missing_recipient_ids and all(item.product.is_active for item in items),
    })


@login_required
@require_POST
def update_cart_quantity_view(request, item_id):
    quantity = cart_quantity(request) if 'quantity' in request.POST else None
    if quantity is None:
        return HttpResponseBadRequest('تعداد بسته باید بین ۱ و ۹۹ باشد.')

    def update_quantity():
        cart = get_object_or_404(Order.objects.select_for_update(), user=request.user, status='cart')
        item = get_object_or_404(cart.items, pk=item_id, product__is_active=True)
        item.quantity = quantity
        item.save(update_fields=['quantity'])

    run_cart_write(update_quantity)
    messages.success(request, 'تعداد بسته به‌روزرسانی شد.')
    return redirect('Dorder:cart_detail')

@login_required
@require_POST
def remove_from_cart_view(request, item_id):
    def remove_item():
        cart = get_object_or_404(Order.objects.select_for_update(), user=request.user, status='cart')
        get_object_or_404(cart.items, id=item_id).delete()

    run_cart_write(remove_item)
    messages.success(request, "محصول از سبد خرید حذف شد.")
    return redirect('Dorder:cart_detail')


CHECKOUT_SALT = 'Dorder.checkout'


def missing_supercell_recipient_ids(items):
    return {item.pk for item in items if not item.supercell_email and requires_supercell_email(item.product)}


def checkout_snapshot(order, items):
    return [
        order.pk,
        [[item.pk, item.product_id, item.quantity, str(item.product.price), item.player_uid,
          item.player_name, item.supercell_email]
         for item in items],
    ]


def submit_order(user, order_id, review_token):
    order = get_object_or_404(Order.objects.select_for_update(), pk=order_id, user=user)
    if order.status in ('pending', 'sandbox_paid'):
        return None
    if order.status != 'cart':
        raise Http404

    items = list(order.items.select_related('product__category').select_for_update().order_by('product_id', 'pk'))
    if not items or any(not item.product.is_active for item in items):
        return 'سبد خالی است یا یکی از محصولات دیگر قابل خرید نیست.'
    if missing_supercell_recipient_ids(items):
        return 'برای بستهٔ کلش ایمیل سوپرسل آیدی ثبت کنید.'

    try:
        reviewed = signing.loads(review_token, salt=CHECKOUT_SALT)
    except signing.BadSignature:
        reviewed = None
    if reviewed != checkout_snapshot(order, items):
        return 'قیمت یا محتویات سبد تغییر کرده است. مبلغ فعلی را بررسی و دوباره تأیید کنید.'

    for item in items:
        item.price = item.product.price
    OrderItem.objects.bulk_update(items, ['price'])
    order.status = 'pending'
    order.save(update_fields=['status', 'updated_at'])
    return None


@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def checkout_view(request, order_id):
    error = None
    if request.method == 'POST':
        error = run_cart_write(lambda: submit_order(
            request.user, order_id, request.POST.get('review_token', ''),
        ))
        if error is None:
            return redirect('Dorder:checkout', order_id=order_id)

    order = get_object_or_404(Order, pk=order_id, user=request.user, status__in=['cart', 'pending', 'sandbox_paid'])
    if order.status == 'sandbox_paid':
        if settings.DEBUG and settings.PAYMENT_SANDBOX_ENABLED:
            return redirect('Dorder:sandbox_payment', order_id=order_id)
        return redirect('Daccount:profile')
    items = list(order.items.select_related('product__category').order_by('product_id', 'pk'))
    if order.status == 'pending':
        return render(request, 'Dorder/checkout.html', {
            'order': order, 'total': sum(item.get_cost() for item in items),
            'sandbox_enabled': settings.DEBUG and settings.PAYMENT_SANDBOX_ENABLED,
        })

    missing_recipient_ids = missing_supercell_recipient_ids(items)
    can_submit = bool(items) and not missing_recipient_ids and all(item.product.is_active for item in items)
    return render(request, 'Dorder/checkout.html', {
        'order': order,
        'items': items,
        'missing_recipient_ids': missing_recipient_ids,
        'can_submit': can_submit,
        'review_token': signing.dumps(checkout_snapshot(order, items), salt=CHECKOUT_SALT) if can_submit else '',
        'total': sum(item.product.price * item.quantity for item in items),
        'error': error,
    }, status=409 if error else 200)
