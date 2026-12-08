from django import forms
from django.contrib import admin

from .models import ContactMessage, Ticket, TicketMessage
from .routing import available_responder


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'email', 'created_at']
    search_fields = ['subject', 'email']
    readonly_fields = ['email', 'subject', 'message', 'created_at']

    def has_add_permission(self, request):
        return False


class TicketAdminForm(forms.ModelForm):
    reply = forms.CharField(label='پاسخ به مشتری', required=False, max_length=3000, widget=forms.Textarea(attrs={'rows': 4}))


class TicketMessageInline(admin.StackedInline):
    model = TicketMessage
    fields = readonly_fields = ('kind', 'body', 'created_at')
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.has_perm('Dsupport.view_ticket')
            or request.user.has_perm('Dsupport.change_ticket')
        )


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    form = TicketAdminForm
    list_display = ['id', 'subject', 'customer', 'status', 'assignee', 'updated_at']
    list_filter = ['status', 'assignee']
    search_fields = ['subject', 'customer__username']
    list_select_related = ['customer', 'assignee']
    readonly_fields = ['subject', 'customer', 'created_at', 'updated_at']
    inlines = [TicketMessageInline]

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):
        reply = form.cleaned_data['reply']
        if reply:
            obj.assignee = request.user
            if obj.status != Ticket.Status.CLOSED:
                obj.status = Ticket.Status.ANSWERED
        elif obj.status == Ticket.Status.WAITING and not obj.assignee_id:
            obj.assignee_id = available_responder()
        super().save_model(request, obj, form, change)
        if reply:
            obj.replies.create(kind=TicketMessage.Kind.STAFF, body=reply)
