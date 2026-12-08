from django.urls import path
from . import views

app_name = 'Dstore'

urlpatterns = [
    path('', views.store_home_view, name='store_home'),
    path('product/<str:product_slug>/', views.product_detail_view, name='product_detail'),
    path('clash-of-clans/skins/', views.clans_skins_view, name='clans_skins'),
    path('clash-of-clans/skins/<slug:slug>/', views.clans_skin_view, name='clans_skin'),
    path('clash-of-clans/gems/<int:amount>/', views.clans_gem_view, name='clans_gem'),
    path('clash-of-clans/offers/<slug:slug>/', views.clans_offer_view, name='clans_offer'),
    path('free-fire/preview/<slug:slug>/', views.fire_preview_view, name='fire_preview'),
    path('clash-royale/preview/<slug:slug>/', views.royale_preview_view, name='royale_preview'),
    path('pubg-mobile/preview/<int:amount>/', views.pubg_preview_view, name='pubg_preview'),
    path('call-of-duty-mobile/preview/<int:amount>/', views.cod_preview_view, name='cod_preview'),
    path('call-of-duty-mobile/preview/<slug:group>/<int:amount>/', views.cod_preview_view, name='cod_pack'),
    path('call-of-duty-mobile/offers/<slug:offer_slug>/', views.cod_offer_view, name='cod_offer'),
    path('call-of-duty-mobile/packages/<slug:slug>/', views.cod_reference_detail_view, name='cod_reference_detail'),
    path('<slug:category_slug>/', views.category_detail_view, name='category_detail'),
]
