
from sqlite3 import SQLITE_BUSY, SQLITE_LOCKED
from time import sleep

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.db import OperationalError, connection, transaction
from django.db.models import F
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from Dstore.models import Product

from .models import Order, OrderItem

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
    product = get_object_or_404(Product, id=product_id, is_active=True)
    try:
        quantity = int(request.POST.get('quantity', '1'))
    except ValueError:
        quantity = 0
    if not 1 <= quantity <= 99:
        return HttpResponseBadRequest('تعداد بسته باید بین ۱ و ۹۹ باشد.')

    def add_item():
        order, _ = Order.objects.select_for_update().get_or_create(user=request.user, status='cart')
        order_item, created = OrderItem.objects.get_or_create(
            order=order, product=product, defaults={'price': product.price, 'quantity': quantity},
        )
        if not created:
            OrderItem.objects.filter(pk=order_item.pk).update(quantity=F('quantity') + quantity)

    run_cart_write(add_item)
    messages.success(request, f"محصول '{product.title}' به سبد خرید اضافه شد.")
    return redirect('Dorder:cart_detail')

@login_required
def cart_detail_view(request):
    order = Order.objects.filter(user=request.user, status='cart').first()
    return render(request, 'Dorder/cart.html', {'order': order})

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


def checkout_snapshot(order, items):
    return [
        order.pk,
        [[item.pk, item.product_id, item.quantity, str(item.product.price)] for item in items],
    ]


def submit_order(user, order_id, review_token):
    order = get_object_or_404(Order.objects.select_for_update(), pk=order_id, user=user)
    if order.status == 'pending':
        return None
    if order.status != 'cart':
        raise Http404

    items = list(order.items.select_related('product').select_for_update().order_by('product_id'))
    if not items or any(not item.product.is_active for item in items):
        return 'سبد خالی است یا یکی از محصولات دیگر قابل خرید نیست.'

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

    order = get_object_or_404(Order, pk=order_id, user=request.user, status__in=['cart', 'pending'])
    items = list(order.items.select_related('product').order_by('product_id'))
    if order.status == 'pending':
        return render(request, 'Dorder/checkout.html', {
            'order': order, 'total': sum(item.get_cost() for item in items),
        })

    can_submit = bool(items) and all(item.product.is_active for item in items)
    return render(request, 'Dorder/checkout.html', {
        'order': order,
        'items': items,
        'can_submit': can_submit,
        'review_token': signing.dumps(checkout_snapshot(order, items), salt=CHECKOUT_SALT) if can_submit else '',
        'total': sum(item.product.price * item.quantity for item in items),
        'error': error,
    }, status=409 if error else 200)
