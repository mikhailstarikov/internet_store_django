from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from orders import views as orders_views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('frontend.urls')),

    # Sales
    path('api/', include('sales.urls')),

    # Accounts 
    path('api/', include('accounts.urls')),

    # basket
    path('api/', include('basket.urls')),
    
    # Orders
    path('api/', include('orders.urls')),

    # Оплата 
    path('api/payment/<int:order_id>/', orders_views.payment_api, name='payment'),
    path('api/payment/<int:order_id>', orders_views.payment_api, name='payment-no-slash'),

    # Products
    path('api/', include('products.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)