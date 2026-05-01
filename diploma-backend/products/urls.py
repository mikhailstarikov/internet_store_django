from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import (
    ProductViewSet, CategoryViewSet, TagViewSet,
    popular_products, limited_products, banners,
    ReviewViewSet, product_detail, product_review
)

router = DefaultRouter()
router.register('catalog', ProductViewSet, basename='product')
router.register('categories', CategoryViewSet, basename='category')
router.register('tags', TagViewSet, basename='tag')
router.register('reviews', ReviewViewSet, basename='review')

urlpatterns = router.urls + [
    # Детальные страницы товаров
    path('product/<int:id>', product_detail, name='product-detail-no-slash'),
    path('product/<int:id>/', product_detail, name='product-detail'),

    # Отзывы
    path('product/<int:id>/review', product_review, name='product-review-no-slash'),
    path('product/<int:id>/review/', product_review, name='product-review'),
    path('product/<int:id>/reviews', product_review, name='product-reviews-no-slash'),
    path('product/<int:id>/reviews/', product_review, name='product-reviews'),

    # Популярные и лимитированные товары
    path('products/popular', popular_products, name='popular-products-no-slash'),
    path('products/popular/', popular_products, name='popular-products'),
    path('products/limited', limited_products, name='limited-products-no-slash'),
    path('products/limited/', limited_products, name='limited-products'),

    # Баннеры
    path('banners', banners, name='banners-no-slash'),
    path('banners/', banners, name='banners'),

    # Категории
    path('categories', CategoryViewSet.as_view({'get': 'list'}), name='categories-no-slash'),
]

urlpatterns += [
    path('catalog', ProductViewSet.as_view({'get': 'list'})),
]