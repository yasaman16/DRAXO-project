from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
from .player import PLAYER_AVATARS, PLAYER_RANKS, PlayerGame

class PlayerForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('player_game', 'player_name', 'player_rank', 'player_avatar')
        labels = {
            'player_game': 'بازی اصلی',
            'player_name': 'نام داخل بازی',
            'player_rank': 'رنک داخل بازی',
            'player_avatar': 'آواتار',
        }
        widgets = {
            'player_name': forms.TextInput(attrs={'dir': 'auto'}),
            'player_avatar': forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['player_game'].required = True
        game = self['player_game'].value()
        self.game_label = dict(PlayerGame.choices).get(game)
        self.is_draxo = game == PlayerGame.DRAXO
        self.fields['player_rank'].choices = [
            ('', 'بعداً انتخاب می‌کنم'), *PLAYER_RANKS.get(game, ())
        ]
        self.fields['player_avatar'].choices = [
            ('', 'پیش‌فرض'), *PLAYER_AVATARS.get(game, ())
        ]


class SignUpForm(UserCreationForm, PlayerForm):
    class Meta(PlayerForm.Meta):
        fields = ('username', 'phone_number', *PlayerForm.Meta.fields)
        widgets = {**PlayerForm.Meta.widgets, 'player_game': forms.HiddenInput}

class LoginForm(AuthenticationForm):
    pass
