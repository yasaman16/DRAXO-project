from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .forms import ContactForm, TicketForm, TicketReplyForm
from .answers import GUIDES, ai_answer, guide_topic
from .models import Ticket, TicketMessage
from .routing import answer_new_ticket, send_to_staff


@never_cache
@require_http_methods(['GET', 'POST'])
def chat_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'login': reverse('Daccount:login') + '?next=/'}, status=401)

    tickets = request.user.support_tickets
    with transaction.atomic():
        ticket = tickets.select_for_update().filter(pk=request.session.get('support_chat')).first()
        if request.method == 'POST':
            handoff = request.POST.get('action') == 'staff'
            form = TicketReplyForm(request.POST)
            if not handoff and not form.is_valid():
                return JsonResponse({'error': 'پیام باید بین ۱ تا ۳۰۰۰ نویسه باشد.'}, status=400)
            if ticket is None or ticket.status == Ticket.Status.CLOSED:
                ticket = tickets.create(subject='گفت‌وگو از صفحهٔ اصلی')
                request.session['support_chat'] = ticket.pk
            if not handoff:
                body = form.cleaned_data['body']
                ticket.replies.create(kind=TicketMessage.Kind.CUSTOMER, body=body)
            if handoff or ticket.status != Ticket.Status.NEW:
                send_to_staff(ticket, allowed_statuses=[Ticket.Status.NEW, Ticket.Status.WAITING, Ticket.Status.ANSWERED])
            else:
                topic = guide_topic('', body)
                answer = ai_answer(topic) if topic else None
                ticket.replies.create(
                    kind=TicketMessage.Kind.ASSISTANT if answer else TicketMessage.Kind.GUIDE,
                    body=answer or GUIDES.get(topic, 'برای بررسی این درخواست، دکمهٔ «درخواست اپراتور» را بزن.'),
                )
            ticket.refresh_from_db()

    return JsonResponse({
        'messages': [
            {'kind': reply.kind, 'name': reply.get_kind_display(), 'body': reply.body}
            for reply in ticket.replies.all()
        ] if ticket else [],
        'status': ticket.status if ticket else Ticket.Status.NEW,
        'label': ticket.get_status_display() if ticket and ticket.status != Ticket.Status.NEW else 'دستیار فروشگاه',
        'url': reverse('Dsupport:ticket', args=[ticket.pk]) if ticket else '',
    })


@require_http_methods(['GET', 'HEAD', 'POST'])
def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'پیام شما برای پشتیبانی ثبت شد.')
            return redirect('Dsupport:contact')
    else:
        form = ContactForm()
    return render(request, 'Dsupport/contact.html', {'form': form})


@login_required
@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def tickets_view(request):
    form = TicketForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        body = form.cleaned_data['body']
        with transaction.atomic():
            ticket = Ticket.objects.create(customer=request.user, subject=form.cleaned_data['subject'])
            ticket.replies.create(kind=TicketMessage.Kind.CUSTOMER, body=body)
        answer_new_ticket(ticket, body)
        return redirect('Dsupport:ticket', pk=ticket.pk)

    tickets = Paginator(request.user.support_tickets.all(), 20).get_page(request.GET.get('page'))
    return render(request, 'Dsupport/tickets.html', {'form': form, 'tickets': tickets})


@login_required
@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def ticket_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, customer=request.user)
    if request.method != 'POST' and request.GET.get('fragment') == 'conversation':
        return render(request, 'Dsupport/_conversation.html', {'ticket': ticket})
    form = TicketReplyForm()
    if request.method == 'POST':
        handoff = request.POST.get('action') == 'staff'
        if not handoff:
            form = TicketReplyForm(request.POST)
        if handoff or form.is_valid():
            with transaction.atomic():
                changed = send_to_staff(ticket, allowed_statuses=[
                    Ticket.Status.NEW, Ticket.Status.WAITING, Ticket.Status.ANSWERED,
                ])
                if changed and not handoff:
                    ticket.replies.create(kind=TicketMessage.Kind.CUSTOMER, body=form.cleaned_data['body'])
            if changed:
                messages.success(request, 'تیکت برای پشتیبان ارسال شد.')
            return redirect('Dsupport:ticket', pk=ticket.pk)

    return render(request, 'Dsupport/ticket.html', {'ticket': ticket, 'form': form})
