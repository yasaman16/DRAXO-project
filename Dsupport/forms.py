from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['email', 'subject', 'message']
        widgets = {
            'email': forms.EmailInput(attrs={'autocomplete': 'email', 'dir': 'ltr'}),
            'message': forms.Textarea(attrs={'rows': 6}),
        }
        error_messages = {
            'email': {
                'required': 'ایمیل پاسخ را وارد کنید.',
                'invalid': 'یک نشانی ایمیل معتبر وارد کنید.',
            },
            'subject': {
                'required': 'موضوع پیام را وارد کنید.',
                'max_length': 'موضوع پیام حداکثر ۱۲۰ نویسه است.',
            },
            'message': {
                'required': 'متن پیام را وارد کنید.',
                'max_length': 'متن پیام حداکثر ۳۰۰۰ نویسه است.',
            },
        }


class TicketReplyForm(forms.Form):
    body = forms.CharField(label='پیام', max_length=3000, widget=forms.Textarea(attrs={'rows': 4}))


class TicketForm(forms.Form):
    subject = forms.CharField(label='موضوع', max_length=120)
    body = forms.CharField(label='پیام', max_length=3000, widget=forms.Textarea(attrs={'rows': 5}))
