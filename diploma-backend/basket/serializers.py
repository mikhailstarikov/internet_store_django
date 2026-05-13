from rest_framework import serializers
from .models import BasketItem


class BasketItemSerializer(serializers.Serializer):
    """
    Сериализатор товара в корзине.
    Соответствует схеме OrderProduct из Swagger (наследует ProductShort).
    """
    id = serializers.IntegerField(source='product.id')
    category = serializers.IntegerField(source='product.category.id')
    title = serializers.CharField(source='product.title')
    description = serializers.CharField(source='product.description', read_only=True, default="")
    freeDelivery = serializers.BooleanField(source='product.free_delivery')

    # В корзине price - это общая стоимость позиции (цена * кол-во)
    price = serializers.SerializerMethodField()

    # count - это количество в корзине (quantity)
    count = serializers.IntegerField(source='quantity')

    # Картинки: массив объектов {src, alt}
    images = serializers.SerializerMethodField()

    # Теги: список ID (или объектов, если фронтенд просит, но обычно ID)
    tags = serializers.SerializerMethodField()

    # Даты и прочее
    date = serializers.DateTimeField(source='product.date', read_only=True)
    reviews = serializers.IntegerField(source='product.reviews_count', read_only=True, default=0)
    rating = serializers.FloatField(source='product.rating', read_only=True, default=0.0)

    def get_price(self, obj):
        # Общая цена за позицию
        return float(obj.product.price * obj.quantity)

    def get_images(self, obj):
        # Формируем массив картинок, как требует Swagger
        return [
            {"src": img.image.url, "alt": getattr(img, 'alt', '')}
            for img in obj.product.images.all()
        ]

    def get_tags(self, obj):
        # Возвращаем список объектов тегов (id, name), как в ProductShort
        return [
            {"id": tag.id, "name": tag.name}
            for tag in obj.product.tags.all()
        ]