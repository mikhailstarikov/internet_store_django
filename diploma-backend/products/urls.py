from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CategoryViewSet, TagViewSet, popular_products, limited_products, banners
from django.urls import path


router = DefaultRouter()
router.register('catalog', ProductViewSet, basename='product')
router.register('categories', CategoryViewSet, basename='category')
router.register('tags', TagViewSet, basename='tag')

urlpatterns = router.urls


urlpatterns = router.urls + [
    path('products/popular/', popular_products, name='popular-products'),
    path('products/limited/', limited_products, name='limited-products'),
    path('banners/', banners, name='banners'),
]