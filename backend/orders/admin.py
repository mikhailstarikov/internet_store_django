from django.contrib import admin
from .models import Order, OrderItem


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'title', 'count', 'price', 'total_price']
    list_filter = ['order']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'created_at', 'fullName', 'email', 'phone',
        'totalCost', 'status', 'city', 'address'
    ]
    list_filter = ['status', 'paymentType', 'deliveryType', 'created_at']
    search_fields = ['fullName', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']

    def get_total_items(self, obj):
        return obj.products.count()
    get_total_items.short_description = 'Товаров'