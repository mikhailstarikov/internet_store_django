from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Category, Tag, Review
from .serializers import (
    ProductSerializer, CategorySerializer, TagSerializer,
    ReviewSerializer, ProductFullSerializer
)
from .pagination import CustomCatalogPagination
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Avg



@api_view(['GET'])
def product_detail(request, id):
    try:
        product = Product.objects.get(id=id)
        serializer = ProductFullSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)



@api_view(['POST'])
def product_review(request, id):
    try:
        product = Product.objects.get(id=id)

        serializer = ReviewSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            # 1. Сохраняем отзыв
            serializer.save(product=product)

            # 2. ПЕРЕРАСЧЁТ РЕЙТИНГА И КОЛИЧЕСТВА ОТЗЫВОВ

            # Считаем средний рейтинг всех отзывов этого товара
            avg_rating = Review.objects.filter(product=product).aggregate(Avg('rate'))['rate__avg']
            if avg_rating is None:
                avg_rating = 0.0

            # Считаем количество отзывов
            reviews_count = Review.objects.filter(product=product).count()

            # Обновляем товар
            product.rating = round(avg_rating, 1)
            product.reviews_count = reviews_count
            product.save()

            return Response({'status': 'success', 'message': 'Review added'}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def popular_products(request):
    """GET /products/popular/ - популярные товары (рейтинг >= 4.0)"""
    # Аннотируем товары средним рейтингом из связанных отзывов
    products = Product.objects.annotate(
        avg_rating=Avg('reviews__rate')
    ).filter(
        avg_rating__gte=4.0  # Фильтруем по аннотированному полю
    ).order_by(
        '-avg_rating'  # Сортируем по убыванию рейтинга
    )[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def limited_products(request):
    products = Product.objects.filter(free_delivery=True)[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def banners(request):
    return Response([])


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('category').prefetch_related('images', 'tags')
    serializer_class = ProductSerializer
    pagination_class = CustomCatalogPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'free_delivery']
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'date', 'rating', 'title']

    def get_queryset(self):
        queryset = super().get_queryset()

        # Поиск по названию (filter[name])
        name = self.request.query_params.get('filter[name]')
        if name and name.strip():
            queryset = queryset.filter(title__icontains=name)

        # Фильтр по цене
        min_price = self.request.query_params.get('filter[minPrice]')
        max_price = self.request.query_params.get('filter[maxPrice]')
        if min_price and min_price.strip():
            try:
                queryset = queryset.filter(price__gte=float(min_price))
            except ValueError:
                pass
        if max_price and max_price.strip():
            try:
                queryset = queryset.filter(price__lte=float(max_price))
            except ValueError:
                pass

        # Фильтр по категории
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Фильтр "в наличии" — ТОЛЬКО если true!
        available = self.request.query_params.get('filter[available]')
        if available and available.lower() == 'true':
            queryset = queryset.filter(count__gt=0)
        # Если false или не передан — НЕ фильтруем (показываем все)

        # Фильтр "бесплатная доставка" — ТОЛЬКО если true!
        free_delivery = self.request.query_params.get('filter[freeDelivery]')
        if free_delivery and free_delivery.lower() == 'true':
            queryset = queryset.filter(free_delivery=True)
        # Если false или не передан — НЕ фильтруем

        # Фильтр по тегам
        tags = self.request.query_params.getlist('tags')
        if tags:
            queryset = queryset.filter(tags__id__in=tags).distinct()

        # Сортировка
        sort_by = self.request.query_params.get('sort')
        sort_type = self.request.query_params.get('sortType', 'dec')

        if sort_by:
            prefix = '-' if sort_type == 'dec' else ''
            field_mapping = {
                'price': 'price',
                'date': 'date',
                'name': 'title',
                'rating': 'rating',
                'reviews': 'rating'
            }
            db_field = field_mapping.get(sort_by, sort_by)
            queryset = queryset.order_by(f'{prefix}{db_field}')

        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductFullSerializer
        return ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().prefetch_related('subcategories')
    serializer_class = CategorySerializer


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all().select_related('product')
    serializer_class = ReviewSerializer
    filterset_fields = ['product']