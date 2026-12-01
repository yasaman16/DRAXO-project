from django.urls import path

from . import views

app_name = 'Dpages'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('game-calendar/', views.game_calendar_view, name='game_calendar'),
    path('events/', views.game_events_view, name='events'),
    path('events/<slug:game_slug>/', views.game_events_view, name='game_events'),
    path('events/<slug:game_slug>/<int:event_id>/join/', views.join_event, name='join_event'),
    path('games/<slug:game_slug>/', views.game_detail_view, name='game_detail'),
]
