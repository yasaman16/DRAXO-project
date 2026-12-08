from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from .answers import GUIDES, ai_answer, guide_topic
from .models import Ticket, TicketMessage


def available_responder():
    app_label = Ticket._meta.app_label
    staff = get_user_model().objects.filter(is_staff=True, is_active=True).filter(
        Q(is_superuser=True)
        | Q(user_permissions__content_type__app_label=app_label, user_permissions__codename='change_ticket')
        | Q(groups__permissions__content_type__app_label=app_label, groups__permissions__codename='change_ticket')
    )
    return staff.annotate(
        queue_size=Count('assigned_support_tickets', filter=Q(
            assigned_support_tickets__status=Ticket.Status.WAITING,
        ), distinct=True)
    ).order_by('queue_size', 'pk').values_list('pk', flat=True).first()


def send_to_staff(ticket, *, allowed_statuses):
    assignee_id = ticket.assignee_id or available_responder()
    return Ticket.objects.filter(pk=ticket.pk, status__in=allowed_statuses).update(
        status=Ticket.Status.WAITING, assignee_id=assignee_id, updated_at=timezone.now(),
    )


def answer_new_ticket(ticket, body):
    topic = guide_topic(ticket.subject, body)
    if not topic:
        send_to_staff(ticket, allowed_statuses=[Ticket.Status.NEW])
        return

    answer = ai_answer(topic)
    kind = TicketMessage.Kind.ASSISTANT if answer else TicketMessage.Kind.GUIDE
    with transaction.atomic():
        if Ticket.objects.filter(pk=ticket.pk, status=Ticket.Status.NEW).update(
            status=Ticket.Status.ANSWERED, updated_at=timezone.now(),
        ):
            ticket.replies.create(kind=kind, body=answer or GUIDES[topic])
