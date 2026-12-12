from django.conf import settings
from django.db import models


class ContactMessage(models.Model):
    email = models.EmailField('ایمیل پاسخ')
    subject = models.CharField('موضوع', max_length=120)
    message = models.TextField('پیام', max_length=3000)
    created_at = models.DateTimeField('زمان ثبت', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'پیام پشتیبانی'
        verbose_name_plural = 'پیام‌های پشتیبانی'

    def __str__(self):
        return self.subject


class Ticket(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'در انتظار بررسی'
        WAITING = 'waiting', 'در صف پشتیبان'
        ANSWERED = 'answered', 'پاسخ داده شده'
        CLOSED = 'closed', 'بسته شده'

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='support_tickets')
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_support_tickets', limit_choices_to={'is_staff': True, 'is_active': True},
    )
    subject = models.CharField('موضوع', max_length=120)
    status = models.CharField('وضعیت', max_length=12, choices=Status, default=Status.NEW, db_index=True)
    created_at = models.DateTimeField('زمان ثبت', auto_now_add=True)
    updated_at = models.DateTimeField('آخرین تغییر', auto_now=True)

    class Meta:
        ordering = ['-updated_at', '-pk']
        verbose_name = 'تیکت'
        verbose_name_plural = 'تیکت‌های پشتیبانی'

    def __str__(self):
        return f'#{self.pk} {self.subject}'


class TicketMessage(models.Model):
    class Kind(models.TextChoices):
        CUSTOMER = 'customer', 'شما'
        ASSISTANT = 'assistant', 'دستیار هوش مصنوعی'
        GUIDE = 'guide', 'راهنمای خودکار'
        STAFF = 'staff', 'پشتیبان DRAXO'

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='replies')
    kind = models.CharField('فرستنده', max_length=10, choices=Kind)
    body = models.TextField('متن پیام', max_length=3000)
    created_at = models.DateTimeField('زمان ثبت', auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'pk']
        verbose_name = 'پیام تیکت'
        verbose_name_plural = 'گفت‌وگو'

    def __str__(self):
        return f"{self.get_kind_display()} - {self.ticket}"
