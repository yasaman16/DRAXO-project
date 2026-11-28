from django.urls import path
from . import views

app_name = 'Dblog'

urlpatterns = [
    path('', views.post_list_view, name='post_list'),
    path('<str:slug>/', views.post_detail_view, name='post_detail'),
]
