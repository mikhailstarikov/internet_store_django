from django.contrib import admin
from .models import Basket, BasketItem


@admin.register(BasketItem)
class BasketItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'basket', 'product', 'quantity', 'get_total_price']
    list_filter = ['basket']

    def get_total_price(self, obj):
        return obj.get_total_price()
    get_total_price.short_description = 'Стоимость'


@admin.register(Basket)
class BasketAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'session_key', 'get_total_items', 'get_total_price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'session_key']

    def get_total_items(self, obj):
        return obj.get_total_items()
    get_total_items.short_description = 'Товаров'

    def get_total_price(self, obj):
        return obj.get_total_price()
    get_total_price.short_description = 'Сумма'