from django.urls import path
from . import sandbox, views

app_name = 'Dorder'

urlpatterns = [
    path('cart/', views.cart_detail_view, name='cart_detail'),
    path('checkout/<int:order_id>/', views.checkout_view, name='checkout'),
    path('sandbox/<int:order_id>/', sandbox.payment_view, name='sandbox_payment'),
    path('add/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('add-cod/', views.add_cod_to_cart_view, name='add_cod_to_cart'),
    path('add-pubg/', views.add_pubg_to_cart_view, name='add_pubg_to_cart'),
    path('add-fire/', views.add_fire_to_cart_view, name='add_fire_to_cart'),
    path('add-royale/', views.add_royale_to_cart_view, name='add_royale_to_cart'),
    path('add-clans/', views.add_clans_to_cart_view, name='add_clans_to_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('quantity/<int:item_id>/', views.update_cart_quantity_view, name='update_cart_quantity'),
]
