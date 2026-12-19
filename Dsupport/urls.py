from django.urls import path

from . import views

app_name = 'Dsupport'
urlpatterns = [
    path('chat/', views.chat_view, name='chat'),
    path('', views.contact_view, name='contact'),
    path('tickets/', views.tickets_view, name='tickets'),
    path('tickets/<int:pk>/', views.ticket_view, name='ticket'),
]
