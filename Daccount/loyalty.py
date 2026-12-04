from datetime import timedelta
from zoneinfo import ZoneInfo

from django.db.models import F, Sum
from django.db.models.functions import TruncWeek
from django.utils import timezone

from Dorder.models import OrderItem
from .player import DRAXO_RANKS


WEEK = timedelta(weeks=1)
TIERS = (0, 1, 4, 8, 13, 26, 39, 52)
WEEKLY_THRESHOLD = 2_000_000


def draxo_rank(user):
    now = timezone.now()
    qualifying_weeks = list(
        OrderItem.objects.filter(
            order__user=user, order__status='completed', order__created_at__lte=now,
        ).annotate(week=TruncWeek('order__created_at', tzinfo=ZoneInfo('Asia/Tehran')))
        .values('week').annotate(total=Sum(F('price') * F('quantity')))
        .filter(total__gt=WEEKLY_THRESHOLD).order_by('week').values_list('week', flat=True)
    )
    if now - user.date_joined < timedelta(days=365):
        streak = 0
        previous = None
        for week in qualifying_weeks:
            streak = streak + 1 if previous and week.date() - previous.date() == WEEK else 1
            if streak == 26:
                break
            previous = week
        else:
            return DRAXO_RANKS[0][0]
    return next(
        rank for minimum, (rank, _) in reversed(tuple(zip(TIERS, DRAXO_RANKS, strict=True)))
        if len(qualifying_weeks) >= minimum
    )
