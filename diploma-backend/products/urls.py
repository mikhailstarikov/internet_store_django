from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import ProductViewSet, CategoryViewSet, TagViewSet, popular_products, limited_products, banners, ReviewViewSet, basket_stub, product_detail, product_review


router = DefaultRouter()
router.register('catalog', ProductViewSet, basename='product')
router.register('categories', CategoryViewSet, basename='category')
router.register('tags', TagViewSet, basename='tag')
router.register('reviews', ReviewViewSet, basename='review')

urlpatterns = router.urls


urlpatterns = router.urls + [
    path('basket/', basket_stub, name='basket'),
    path('product/<int:id>/', product_detail, name='product-detail'),
    path('product/<int:id>/review/', product_review, name='product-review'),
    path('products/popular/', popular_products, name='popular-products'),
    path('products/limited/', limited_products, name='limited-products'),
    path('banners/', banners, name='banners'),
]