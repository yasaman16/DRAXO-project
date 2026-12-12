from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.core.exceptions import ValidationError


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

    def __str__(self):
        return f"{self.user} - {self.event}"

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('event', 'user'), name='unique_game_event_registration'),
        ]


class GameBuild(models.Model):
    class Mode(models.TextChoices):
        MULTIPLAYER = 'mp', 'مولتی‌پلیر'
        BATTLE_ROYALE = 'br', 'بتل رویال'
        DECK = 'deck', 'دک کلش رویال'

    slug = models.SlugField(unique=True)
    title = models.CharField('عنوان ترکیب', max_length=100)
    item = models.CharField('نام گان یا کارت اصلی', max_length=80)
    aliases = models.CharField('نام‌های جایگزین برای جستجو', max_length=160, blank=True)
    category = models.CharField('کلاس یا سبک', max_length=60)
    mode = models.CharField('حالت بازی', max_length=4, choices=Mode.choices)
    summary = models.TextField('توضیح ترکیب', blank=True)
    perks = models.CharField('پرک‌ها', max_length=200, blank=True)
    season = models.CharField('فصل یا نسخهٔ بازی', max_length=60, blank=True)
    image = models.ImageField('تصویر اختصاصی', upload_to='game-builds/', blank=True)
    published = models.BooleanField('منتشر شود', default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-updated_at', 'pk')
        verbose_name = 'ترکیب بازی'
        verbose_name_plural = 'ترکیب‌های بازی'

    def __str__(self):
        return f'{self.item} · {self.title}'


class BuildPiece(models.Model):
    class RoyaleForm(models.TextChoices):
        EVOLUTION = 'evo', 'تکامل'
        HERO = 'hero', 'هیرو'

    build = models.ForeignKey(GameBuild, on_delete=models.CASCADE, related_name='pieces')
    position = models.PositiveSmallIntegerField('ترتیب', validators=[MinValueValidator(1)])
    slot = models.CharField('جایگاه یا نقش کارت', max_length=60, blank=True)
    name = models.CharField('نام داخل بازی', max_length=100)

    note = models.CharField('توضیح کوتاه', max_length=160, blank=True)
    royale_form = models.CharField('نسخهٔ کارت کلش', max_length=4, choices=RoyaleForm.choices, blank=True)

    class Meta:
        ordering = ('position',)
        constraints = [
            models.UniqueConstraint(fields=('build', 'position'), name='unique_build_piece_position'),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.build_id or getattr(self, 'build', None):
            limit = 8 if self.build.mode == GameBuild.Mode.DECK else 5
            if self.royale_form and self.build.mode != GameBuild.Mode.DECK:
                raise ValidationError({'royale_form': 'این گزینه برای کارت‌های کلش رویال است.'})
            if self.position is not None and self.position > limit:
                raise ValidationError({'position': f'ترتیب باید بین ۱ تا {limit} باشد.'})
