from rest_framework import serializers
from rest_framework.serializers import CharField
from .models import Product, Category, ProductImage, Review, Tag


class ImageSerializer(serializers.Serializer):
    src = serializers.SerializerMethodField()
    alt = serializers.CharField(read_only=True, default="")

    def get_src(self, obj):
        if hasattr(obj, 'image'):
            return obj.image.url if obj.image else ""
        if hasattr(obj, 'icon'):
            return obj.icon.url if obj.icon else ""
        return ""


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class CategorySerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='name', read_only=True)
    image = ImageSerializer(source='icon', read_only=True)
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'parent', 'subcategories']

    def get_subcategories(self, obj):
        subcategories = obj.subcategories.all()
        return [
            {
                'id': sub.id,
                'title': sub.name,
                'image': {
                    'src': sub.icon.url if sub.icon else '',
                    'alt': ''
                }
            }
            for sub in subcategories
        ]


class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.SerializerMethodField()
    alt = serializers.CharField(read_only=True, default="")

    class Meta:
        model = ProductImage
        fields = ['src', 'alt']

    def get_src(self, obj):
        return obj.image.url if obj.image else ""


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'author', 'email', 'text', 'rate', 'date']
        read_only_fields = ['date']


class ProductSerializer(serializers.ModelSerializer):
    fullDescription = serializers.CharField(source='full_description', read_only=True)
    freeDelivery = serializers.BooleanField(source='free_delivery', read_only=True)
    category = serializers.PrimaryKeyRelatedField(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    date = CharField(read_only=True)
    reviews = serializers.IntegerField(source='reviews_count', read_only=True)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.date:
            data['date'] = instance.date.strftime('%a %b %d %Y %H:%M:%S GMT+0300 (Moscow Standard Time)')
        return data

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title',
            'description', 'fullDescription', 'freeDelivery',
            'images', 'tags', 'reviews', 'reviews_count', 'rating'
        ]
        read_only_fields = ['reviews', 'rating']


class ProductFullSerializer(serializers.ModelSerializer):
    fullDescription = serializers.CharField(source='full_description', read_only=True)
    freeDelivery = serializers.BooleanField(source='free_delivery', read_only=True)
    category = serializers.PrimaryKeyRelatedField(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    specifications = serializers.SerializerMethodField()

    def get_specifications(self, obj):
        return []

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.date:
            data['date'] = instance.date.strftime('%a %b %d %Y %H:%M:%S GMT+0300 (Moscow Standard Time)')
        return data

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title',
            'description', 'fullDescription', 'freeDelivery',
            'images', 'tags', 'reviews', 'specifications', 'rating', 'reviews_count'
        ]
        read_only_fields = ['reviews', 'rating', 'reviews_count']