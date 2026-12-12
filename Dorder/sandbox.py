from uuid import uuid4

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .models import Order
from .views import run_cart_write

PAYMENT_SALT = 'Dorder.sandbox'


def payment_snapshot(order, amount):
    return [order.pk, order.user_id, str(amount)]


def record_payment(user, order_id, token):
    order = get_object_or_404(
        Order.objects.select_for_update(), pk=order_id, user=user,
        status__in=['pending', 'sandbox_paid'],
    )
    if order.status == 'sandbox_paid':
        return True

    amount = order.get_total_price()
    if amount <= 0 or token != payment_snapshot(order, amount):
        return False

    order.status = 'sandbox_paid'
    order.sandbox_reference = uuid4()
    order.save(update_fields=['status', 'sandbox_reference', 'updated_at'])
    return True


@never_cache
@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def payment_view(request, order_id):
    if not (settings.DEBUG and settings.PAYMENT_SANDBOX_ENABLED):
        raise Http404

    order = get_object_or_404(
        Order.objects.prefetch_related('items'), pk=order_id, user=request.user,
        status__in=['pending', 'sandbox_paid'],
    )
    amount = order.get_total_price()
    if request.method != 'POST':
        return render(request, 'Dorder/sandbox.html', {
            'order': order,
            'amount': amount,
            'payment_token': signing.dumps(payment_snapshot(order, amount), salt=PAYMENT_SALT),
        })

    if order.status == 'sandbox_paid':
        return redirect('Dorder:sandbox_payment', order_id=order_id)
    outcome = request.POST.get('outcome')
    if outcome not in ('success', 'failure', 'cancel'):
        return HttpResponseBadRequest('نتیجهٔ آزمایش معتبر نیست.')
    if outcome == 'cancel':
        messages.info(request, 'پرداخت آزمایشی لغو شد.')
        return redirect('Dorder:checkout', order_id=order_id)
    if outcome == 'failure':
        messages.error(request, 'پرداخت آزمایشی ناموفق بود. می‌توانید دوباره امتحان کنید.')
        return redirect('Dorder:sandbox_payment', order_id=order_id)

    try:
        token = signing.loads(request.POST.get('payment_token', ''), salt=PAYMENT_SALT, max_age=900)
    except signing.BadSignature:
        token = None

    if not run_cart_write(lambda: record_payment(request.user, order_id, token)):
        messages.error(request, 'مبلغ یا اعتبار فرم تغییر کرده است. سفارش را دوباره بررسی کنید.')
    return redirect('Dorder:sandbox_payment', order_id=order_id)
