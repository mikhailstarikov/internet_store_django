from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product


User = get_user_model()


class Basket(models.Model):
    """Корзина пользователя"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='basket',
        null=True,  # Для анонимных пользователей (сессия)
        blank=True
    )
    session_key = models.CharField(max_length=40, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"

    def __str__(self):
        if self.user:
            return f"Корзина {self.user.username}"
        return f"Корзина (сессия: {self.session_key})"

    def get_total_price(self):
        """Общая стоимость корзины"""
        return sum(item.get_total_price() for item in self.items.all())

    def get_total_items(self):
        """Общее количество товаров"""
        return sum(item.quantity for item in self.items.all())


class BasketItem(models.Model):
    """Товар в корзине"""
    basket = models.ForeignKey(
        Basket,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Товар в корзине"
        verbose_name_plural = "Товары в корзине"
        unique_together = ['basket', 'product']  # Один товар может быть только один раз в корзине

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"

    def get_total_price(self):
        """Стоимость позиции (цена * количество)"""
        return self.product.price * self.quantity