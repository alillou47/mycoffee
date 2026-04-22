from django.urls import path
from . import views


urlpatterns=[
    path('signin/', views.signin, name = 'signin'),
    path('signout/', views.signout, name = 'signout'),
    path('signup/', views.signup, name = 'signup'),
    path('profile/', views.profile, name= 'profile'),
    path('product_favorite/<int:prod_fav_id>', views.product_favorite, name="product_favorite"),
    path('show_product_favorite', views.show_product_favorite, name="show_product_favorite"),
    path('api/login/', views.api_login, name='api_login'),
    path('api/me/', views.api_me, name='api_me'),
    path('api/logout/', views.api_logout, name='api_logout'),
]