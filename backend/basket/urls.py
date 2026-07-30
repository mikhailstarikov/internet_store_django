from django.urls import path
from . import views

urlpatterns = [
    path('', views.basket_api, name='basket-api'),
    path('basket/', views.basket_api, name='basket-slash'),
    path('basket', views.basket_api, name='basket-no-slash'),
]