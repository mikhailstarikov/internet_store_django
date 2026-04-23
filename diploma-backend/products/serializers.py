from rest_framework import serializers
from .models import Product, Category, ProductImage, Tag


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

    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'parent']


class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.SerializerMethodField()
    alt = serializers.CharField(read_only=True, default="")

    class Meta:
        model = ProductImage
        fields = ['src', 'alt']

    def get_src(self, obj):
        return obj.image.url if obj.image else ""


class ProductSerializer(serializers.ModelSerializer):
    fullDescription = serializers.CharField(source='full_description', read_only=True)
    freeDelivery = serializers.BooleanField(source='free_delivery', read_only=True)
    reviews = serializers.IntegerField(source='reviews_count', read_only=True)

    category = serializers.PrimaryKeyRelatedField(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title',
            'description', 'fullDescription', 'freeDelivery',
            'images', 'tags', 'reviews', 'rating'
        ]