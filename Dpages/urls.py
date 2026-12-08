from django.urls import path
from django.views.generic import TemplateView

from . import music, views
from . import game_tools

app_name = 'Dpages'

urlpatterns = [
    path('music/', music.library, name='music'),
    path('music/<slug:slug>/listen/', music.stream, name='music_stream'),
    path('music/<slug:slug>/download/', music.download, name='music_download'),
    path('tools/', game_tools.index, name='tools'),
    path('tools/codm-loadouts/weapons/<slug:weapon_slug>/', game_tools.codm_directory, name='codm_weapon'),
    path('tools/<slug:tool>/', game_tools.catalog, name='tool_catalog'),
    path('tools/<slug:tool>/<slug:slug>/', game_tools.catalog, name='tool_build'),
    path('', views.home_view, name='home'),
    path('about/', TemplateView.as_view(template_name='Dpages/about.html'), name='about'),
    path('game-calendar/', views.game_calendar_view, name='game_calendar'),
    path('events/', views.game_events_view, name='events'),
    path('events/<slug:game_slug>/', views.game_events_view, name='game_events'),
    path('events/<slug:game_slug>/<int:event_id>/join/', views.join_event, name='join_event'),
    path('games/<slug:game_slug>/', views.game_detail_view, name='game_detail'),
]
