from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product


class OrderItemSerializer(serializers.Serializer):

    # Поля из ProductShort
    id = serializers.IntegerField(source='product.id')
    category = serializers.IntegerField(source='product.category.id')
    title = serializers.CharField(source='product.title')
    description = serializers.CharField(source='product.description', read_only=True, default="")
    fullDescription = serializers.CharField(source='product.full_description', read_only=True, default="")
    freeDelivery = serializers.BooleanField(source='product.free_delivery')
    date = serializers.DateTimeField(source='product.date', read_only=True)
    reviews = serializers.IntegerField(source='product.reviews_count', read_only=True, default=0)
    rating = serializers.FloatField(source='product.rating', read_only=True, default=0.0)


    images = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()


    price = serializers.DecimalField(source='total_price', max_digits=10, decimal_places=2)
    count = serializers.IntegerField()

    def get_images(self, obj):
        return [
            {"src": img.image.url, "alt": getattr(img, 'alt', '')}
            for img in obj.product.images.all()
        ]

    def get_tags(self, obj):
        return [
            {"id": tag.id, "name": tag.name}
            for tag in obj.product.tags.all()
        ]


class OrderSerializer(serializers.ModelSerializer):
    """
    Сериализатор заказа (соответствует Order в Swagger).
    """
    products = OrderItemSerializer(many=True, read_only=True)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'createdAt', 'fullName', 'email', 'phone',
            'deliveryType', 'paymentType', 'totalCost', 'status',
            'city', 'address', 'products'
        ]
        read_only_fields = ['id', 'createdAt', 'products', 'totalCost', 'status']