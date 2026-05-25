from django.db import models
from products.models import Product  # или из своего приложения с товарами

class SaleItem(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='sale')
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    date_from = models.CharField(max_length=5, default='01-01')  
    date_to = models.CharField(max_length=5, default='12-31')    
    
    class Meta:
        verbose_name = 'Скидка'
        verbose_name_plural = 'Скидки'
    
    def __str__(self):
        return f"Sale: {self.product.title}"