from django.contrib import admin
from .models import SaleItem

@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'sale_price', 'date_from', 'date_to')
    list_filter = ('date_from', 'date_to')
    search_fields = ('product__title',)