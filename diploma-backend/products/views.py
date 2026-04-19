from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('category').prefetch_related('images', 'tags')
    serializer_class = ProductSerializer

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