from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class GameEvent(models.Model):
    game_slug = models.SlugField()
    title = models.CharField(max_length=120)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    registration_opens = models.DateTimeField()
    registration_closes = models.DateTimeField()
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    reward = models.CharField(max_length=200, blank=True)
    rules = models.TextField(blank=True)
    results = models.TextField(blank=True)
    published = models.BooleanField(default=False)

    class Meta:
        ordering = ('starts_at', 'pk')
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    capacity__gt=0,
                    registration_closes__gt=models.F('registration_opens'),
                    starts_at__gte=models.F('registration_closes'),
                    ends_at__gt=models.F('starts_at'),
                ),
                name='game_event_valid_schedule_and_capacity',
            ),
        ]

    def __str__(self):
        return self.title


class EventRegistration(models.Model):
    event = models.ForeignKey(GameEvent, on_delete=models.CASCADE, related_name='registrations')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('event', 'user'), name='unique_game_event_registration'),
        ]
