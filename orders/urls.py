from django.urls import path
from . import views

urlpatterns = [

    path('add_to_cart',views.add_to_cart, name = 'add_to_cart'),
    path('cart',views.cart, name = 'cart'),
    path('remove_from_cart/<int:orderdetail_id>',views.remove_from_cart, name = 'remove_from_cart'),
    path('add_qty/<int:orderdetail_id>',views.add_qty, name = 'add_qty'),
    path('sub_qty/<int:orderdetail_id>',views.sub_qty, name = 'sub_qty'),
    path('payment',views.payment, name = 'payment'),
    path('api/cart/', views.api_cart, name='api_cart'),
    path('api/cart/add/', views.api_cart_add, name='api_cart_add'),
    path('api/cart/remove/', views.api_cart_remove, name='api_cart_remove'),
    path('api/cart/update-qty/', views.api_cart_update_qty, name='api_cart_update_qty'),
    path('api/checkout/', views.api_checkout, name='api_checkout'),
    path('api/history/', views.api_order_history, name='api_order_history'),
]
