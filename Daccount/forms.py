from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
from .player import COMIC_AVATARS, PLAYER_AVATARS, PLAYER_RANKS, AvatarColor, PlayerAvatar, PlayerGame

class PlayerForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('player_game', 'player_name', 'player_rank', 'player_avatar', 'player_avatar_color')
        labels = {
            'player_game': 'بازی اصلی',
            'player_name': 'نام داخل بازی',
            'player_rank': 'رنک داخل بازی',
            'player_avatar': 'آواتار',
            'player_avatar_color': 'رنگ پس‌زمینه',
        }
        widgets = {
            'player_name': forms.TextInput(attrs={'dir': 'auto'}),
            'player_avatar': forms.RadioSelect,
            'player_avatar_color': forms.RadioSelect,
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
        portraits = COMIC_AVATARS.get(game, ())
        if self.is_draxo:
            portraits = [*PlayerAvatar.choices[22:], *portraits]
        self.legacy_avatars = PLAYER_AVATARS.get(game, ())
        self.comic_avatar_values = {value for value, _ in portraits}
        self.fields['player_avatar'].choices = [
            ('', 'پیش‌فرض'), *portraits, *self.legacy_avatars,
        ]
        default_avatar = portraits[0][0] if portraits else ''
        self.initial['player_avatar'] = self.initial.get('player_avatar') or default_avatar
        self.fields['player_avatar_color'].choices = AvatarColor.choices
        self.initial['player_avatar_color'] = self.initial.get('player_avatar_color') or AvatarColor.SKY
        avatar = self['player_avatar'].value()
        self.preview_avatar = avatar if avatar and avatar in dict(self.fields['player_avatar'].choices) else default_avatar
        self.preview_color = self['player_avatar_color'].value() or AvatarColor.SKY
        if self.is_draxo:
            self.fields['player_name'].label = 'نام نمایشی'


class SignUpForm(UserCreationForm, PlayerForm):
    class Meta(PlayerForm.Meta):
        fields = ('username', 'phone_number', *PlayerForm.Meta.fields)
        widgets = {**PlayerForm.Meta.widgets, 'player_game': forms.HiddenInput}

class LoginForm(AuthenticationForm):
    pass
