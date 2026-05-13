from django.urls import path
from .views import (
    ProductViewSet, CategoryViewSet, TagViewSet,
    popular_products, limited_products, banners,
    product_detail, product_review
)
from rest_framework.routers import DefaultRouter

# 1. Настраиваем роутер (только для catalog, categories, tags)
router = DefaultRouter()
router.register('catalog', ProductViewSet, basename='product')
router.register('categories', CategoryViewSet, basename='category')
router.register('tags', TagViewSet, basename='tag')

# 2. Ручные пути (строго ПЕРЕД router.urls)
urlpatterns = [
    # --- ОТЗЫВЫ (Самое важное для фронтенда) ---
    # Фронтенд шлет POST на /api/product/{id}/reviews/ (во множественном числе)
    # path('product/<int:id>/reviews/', product_review, name='product-reviews'),
    path('product/<int:id>/reviews', product_review, name='product-reviews-no-slash'),

    # По Swagger (в единственном числе)
    # path('product/<int:id>/review/', product_review, name='product-review'),
    path('product/<int:id>/review', product_review, name='product-review-no-slash'),

    # --- ДЕТАЛЬНАЯ СТРАНИЦА ТОВАРА ---
    # path('product/<int:id>/', product_detail, name='product-detail'),
    path('product/<int:id>', product_detail, name='product-detail-no-slash'),

    # --- ПОПУЛЯРНЫЕ / ЛИМИТИРОВАННЫЕ ---
    path('products/popular/', popular_products, name='popular-products'),
    path('products/popular', popular_products, name='popular-products-no-slash'),
    path('products/limited/', limited_products, name='limited-products'),
    path('products/limited', limited_products, name='limited-products-no-slash'),

    # --- БАННЕРЫ ---
    path('banners/', banners, name='banners'),
    path('banners', banners, name='banners-no-slash'),

    # --- КАТЕГОРИИ ---
    path('categories/', CategoryViewSet.as_view({'get': 'list'}), name='categories'),
    path('categories', CategoryViewSet.as_view({'get': 'list'}), name='categories-no-slash'),

    *router.urls,
]