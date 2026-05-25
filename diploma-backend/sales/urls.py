from django.urls import path
from . import views

urlpatterns = [
    path('', views.sales_api, name='sales'),
    path('sales/', views.sales_api, name='sales-slash'),
]