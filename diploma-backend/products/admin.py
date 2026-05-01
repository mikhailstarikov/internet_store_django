from django.contrib import admin
from .models import Category, Product, ProductImage, Tag, Review

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price', 'count', 'free_delivery')
    list_filter = ('category', 'free_delivery')
    search_fields = ('title', 'description')
    inlines = [ProductImageInline]

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'author', 'rate', 'date')
    list_filter = ('product', 'rate', 'date')
    search_fields = ('author', 'text', 'product__title')
    readonly_fields = ('date',)