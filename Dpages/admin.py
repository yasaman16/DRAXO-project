from django import forms
from django.contrib import admin

from .models import BuildPiece, GameBuild, GameEvent
from .views import GAMES


@admin.register(GameEvent)
class GameEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'game_slug', 'starts_at', 'capacity', 'published')
    list_filter = ('game_slug', 'published')

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'game_slug':
            return forms.ChoiceField(choices=[(slug, game[0]) for slug, game in GAMES.items()])
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class BuildPieceInline(admin.TabularInline):
    model = BuildPiece
    extra = 1


@admin.register(GameBuild)
class GameBuildAdmin(admin.ModelAdmin):
    list_display = ('item', 'title', 'mode', 'category', 'season', 'published', 'updated_at')
    list_filter = ('mode', 'category', 'published')
    search_fields = ('title', 'item', 'aliases', 'pieces__name')
    prepopulated_fields = {'slug': ('item', 'mode', 'title')}
    inlines = (BuildPieceInline,)
