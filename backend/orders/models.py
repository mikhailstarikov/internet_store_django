from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product
import uuid

User = get_user_model()


class Order(models.Model):
    """Модель заказа"""

    # Статусы заказа
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('accepted', 'Принят'),
        ('paid', 'Оплачен'),
        ('cancelled', 'Отменен'),
    ]

    # Типы оплаты
    PAYMENT_CHOICES = [
        ('online', 'Онлайн'),
        ('cash', 'Наличными'),
    ]

    # Типы доставки
    DELIVERY_CHOICES = [
        ('free', 'Бесплатно'),
        ('express', 'Экспресс'),
    ]

    # Основные поля
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)  # Уникальный ID заказа
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='orders')

    # Данные заказчика
    fullName = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    # Параметры заказа
    deliveryType = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default='free')
    paymentType = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='online')
    totalCost = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')

    # Адрес доставки
    city = models.CharField(max_length=255)
    address = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.pk} от {self.fullName}"


class OrderItem(models.Model):
    """Товары в заказе (копия товаров из корзины)"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='products')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)

    # Копируем данные товара на момент покупки (чтобы цена не менялась в истории)
    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Цена за единицу на момент покупки
    total_price = models.DecimalField(max_digits=10, decimal_places=2)  # Итоговая цена (price * count)
    count = models.PositiveIntegerField(default=1)

    # Метаданные товара для отображения
    category = models.PositiveIntegerField()
    date = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True)
    fullDescription = models.TextField(blank=True)
    freeDelivery = models.BooleanField(default=False)


    class Meta:
        verbose_name = "Товар в заказе"
        verbose_name_plural = "Товары в заказе"

    def __str__(self):
        return f"{self.title} x {self.count}"