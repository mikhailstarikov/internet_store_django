from django.urls import path
from . import views

urlpatterns = [
    path('', views.orders_api, name='orders'),
    path('orders/', views.orders_api, name='orders'),
    path('orders', views.orders_api, name='orders-no-slash'),
    path('<int:order_id>/', views.order_detail_api, name='order-detail'),
    path('<int:order_id>', views.order_detail_api, name='order-detail-no-slash'),
    path('order/<int:order_id>/', views.order_detail_api, name='order-detail-singular'),
    path('order/<int:order_id>', views.order_detail_api, name='order-detail-singular-no-slash'),
]