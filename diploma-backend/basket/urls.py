from django.urls import path
from . import views

urlpatterns = [
    path('', views.basket_api, name='basket-api'),
]