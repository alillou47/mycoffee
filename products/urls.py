from django.urls import path
from . import views

urlpatterns=[
    path('', views.products, name = 'products'),
    path('<int:prod_id>', views.product, name = 'product'),
    path('search', views.search, name = 'search'),
    path('api/', views.products_api, name='products_api'),
    path('api/<int:prod_id>/', views.product_api, name='product_api'),
]
