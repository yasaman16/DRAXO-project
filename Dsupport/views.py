from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .forms import ContactForm, TicketForm, TicketReplyForm
from .models import Ticket, TicketMessage
from .routing import answer_new_ticket, send_to_staff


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
