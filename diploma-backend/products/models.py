from django.db import models

class Category(models.Model):
    title = models.CharField(max_length=100)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    image = models.JSONField(default=dict)  # { "src": "...", "alt": "..." }

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    count = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    fullDescription = models.TextField(blank=True)
    freeDelivery = models.BooleanField(default=False)
    images = models.JSONField(default=list)
    tags = models.JSONField(default=list)
    reviews = models.IntegerField(default=0)
    rating = models.FloatField(default=0.0)
