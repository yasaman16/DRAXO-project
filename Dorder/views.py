
from sqlite3 import SQLITE_BUSY, SQLITE_LOCKED
from time import sleep

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import OperationalError, connection, transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from Dstore.models import Product

from .models import Order, OrderItem

@login_required
@require_POST
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    for attempt in range(5):
        try:
            with transaction.atomic():
                order, _ = Order.objects.get_or_create(user=request.user, status='cart')
                order_item, created = OrderItem.objects.get_or_create(
                    order=order, product=product, defaults={'price': product.price},
                )
                if not created:
                    OrderItem.objects.filter(pk=order_item.pk).update(quantity=F('quantity') + 1)
            break
        except OperationalError as exc:
            # SQLite can reject a read-to-write upgrade while another request writes.
            error_code = getattr(exc.__cause__, 'sqlite_errorcode', 0)
            if connection.vendor != 'sqlite' or error_code & 0xff not in (SQLITE_BUSY, SQLITE_LOCKED) or attempt == 4:
                raise
            sleep(.01 * 2**attempt)

    messages.success(request, f"محصول '{product.title}' به سبد خرید اضافه شد.")
    return redirect('Dorder:cart_detail')

@login_required
def cart_detail_view(request):
    order = Order.objects.filter(user=request.user, status='cart').first()
    return render(request, 'Dorder/cart.html', {'order': order})

@login_required
@require_POST
def remove_from_cart_view(request, item_id):
    cart_items = OrderItem.objects.filter(order__user=request.user, order__status='cart')
    item = get_object_or_404(cart_items, id=item_id)
    item.delete()
    messages.success(request, "محصول از سبد خرید حذف شد.")
    return redirect('Dorder:cart_detail')
