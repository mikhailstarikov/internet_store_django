from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from orders import views as orders_views
from accounts import views as accounts_views


urlpatterns = [
    path('admin/', admin.site.urls),

    # 1. Frontend (страницы)
    path('', include('frontend.urls')),

    # 2. Accounts - пути БЕЗ api/ (для страниц) и С api/
    path('sign-up/', accounts_views.sign_up, name='sign-up'),
    path('sign-up', accounts_views.sign_up, name='sign-up-no-slash'),
    path('sign-in/', accounts_views.sign_in, name='sign-in'),
    path('sign-in', accounts_views.sign_in, name='sign-in-no-slash'),
    path('sign-out/', accounts_views.sign_out, name='sign-out'),
    path('sign-out', accounts_views.sign_out, name='sign-out-no-slash'),

    path('profile/', accounts_views.profile, name='profile'),
    path('profile', accounts_views.profile, name='profile-no-slash'),
    path('profile/avatar/', accounts_views.profile_avatar, name='profile-avatar'),
    path('profile/avatar', accounts_views.profile_avatar, name='profile-avatar-no-slash'),
    path('profile/password/', accounts_views.profile_password, name='profile-password'),
    path('profile/password', accounts_views.profile_password, name='profile-password-no-slash'),

    # API версии (если фронтенд вдруг стучится через /api/)
    path('api/sign-up/', accounts_views.sign_up, name='api-sign-up'),
    path('api/sign-up', accounts_views.sign_up, name='api-sign-up-no-slash'),
    path('api/sign-in/', accounts_views.sign_in, name='api-sign-in'),
    path('api/sign-in', accounts_views.sign_in, name='api-sign-in-no-slash'),
    path('api/sign-out/', accounts_views.sign_out, name='api-sign-out'),
    path('api/sign-out', accounts_views.sign_out, name='api-sign-out-no-slash'),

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