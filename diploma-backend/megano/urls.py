from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from orders import views as orders_views
from accounts import views as accounts_views  # <-- Импорт напрямую

urlpatterns = [
    path('admin/', admin.site.urls),

    # 1. Frontend (страницы)
    path('', include('frontend.urls')),

    # 2. Accounts
    path('', include('accounts.urls')),


    # 3. Basket
    path('api/basket', include('basket.urls')),
    path('api/basket/', include('basket.urls')),

    # 4. Orders
    path('api/orders/', include('orders.urls')),
    path('api/orders', include('orders.urls')),
    path('api/order/', include('orders.urls')),
    path('api/order', include('orders.urls')),

    path('api/payment/<int:order_id>/', orders_views.payment_api, name='payment'),
    path('api/payment/<int:order_id>', orders_views.payment_api, name='payment-no-slash'),

    # 5. Products
    path('api/', include('products.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)