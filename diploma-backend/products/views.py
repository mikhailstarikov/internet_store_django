from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Category, Tag
from .serializers import ProductSerializer, CategorySerializer, TagSerializer
from .pagination import CustomCatalogPagination
from rest_framework.decorators import api_view
from rest_framework.response import Response

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('category').prefetch_related('images', 'tags')
    serializer_class = ProductSerializer

    pagination_class = CustomCatalogPagination

    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]

    # Поля, по которым можно фильтровать
    filterset_fields = {
        'price': ['gte', 'lte'],  # Цена больше/меньше
        'title': ['icontains'],  # Поиск по названию (частичное совпадение)
        'free_delivery': ['exact'],  # Бесплатная доставка да/нет
        'category': ['exact'],  # Фильтр по ID категории
    }

    # Поля, по которым можно сортировать
    ordering_fields = ['price', 'rating', 'date', 'reviews_count']
    ordering = ['-date']


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().select_related('parent')
    serializer_class = CategorySerializer


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


@api_view(['GET'])
def popular_products(request):
    """GET /products/popular/ - популярные товары"""
    products = Product.objects.filter(rating__gte=4.0)[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def limited_products(request):
    """GET /products/limited/ - товары ограниченной серии"""
    products = Product.objects.filter(free_delivery=True)[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def banners(request):
    """GET /banners/ - баннеры (пока пустой список)"""
    return Response([])