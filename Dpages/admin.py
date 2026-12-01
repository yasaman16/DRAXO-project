from django import forms
from django.contrib import admin

from .models import GameEvent
from .views import GAMES


@admin.register(GameEvent)
class GameEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'game_slug', 'starts_at', 'capacity', 'published')
    list_filter = ('game_slug', 'published')

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'game_slug':
            return forms.ChoiceField(choices=[(slug, game[0]) for slug, game in GAMES.items()])
        return super().formfield_for_dbfield(db_field, request, **kwargs)
