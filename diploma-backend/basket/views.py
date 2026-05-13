from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from products.models import Product
from .models import Basket, BasketItem
from .serializers import BasketItemSerializer

SESSION_CART_KEY = 'user_cart'


def _format_product_for_cart(product, count):
    """Формирует словарь в точном соответствии с BasketItemSerializer/Swagger"""
    return {
        'id': product.id,
        'category': product.category.id if product.category else None,
        'title': product.title,
        'description': getattr(product, 'description', '') or '',
        'freeDelivery': getattr(product, 'free_delivery', False),
        'price': float(product.price * count),
        'count': count,
        'images': [{"src": img.image.url, "alt": getattr(img, 'alt', '')} for img in product.images.all()],
        'tags': [{"id": tag.id, "name": tag.name} for tag in product.tags.all()],
        'date': product.date.strftime('%a %b %d %Y %H:%M:%S %Z%z') if product.date else '',
        'reviews': getattr(product, 'reviews_count', 0),
        'rating': float(getattr(product, 'rating', 0.0))
    }


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([AllowAny])
def basket_api(request):
    """Единый endpoint корзины: БД для авторизованных, сессия для анонимов"""
    if request.user.is_authenticated:
        return _handle_db_cart(request)
    return _handle_session_cart(request)


# ─────────────────────────────────────────────────────────────
# ЛОГИКА ДЛЯ АВТОРИЗОВАННЫХ (БД)
# ─────────────────────────────────────────────────────────────
def _handle_db_cart(request):
    basket, _ = Basket.objects.get_or_create(user=request.user)

    if request.method == 'GET':
        items = BasketItem.objects.filter(basket=basket).select_related('product')
        return Response(BasketItemSerializer(items, many=True).data)

    elif request.method == 'POST':
        product_id = request.data.get('id')
        count = request.data.get('count', 1)

        if not product_id:
            return Response({"error": "Product ID required"}, status=status.HTTP_400_BAD_REQUEST)

        product = Product.objects.get(id=product_id)

        # ✅ ИСПРАВЛЕНО: используем defaults, чтобы избежать двойного добавления
        item, created = BasketItem.objects.get_or_create(
            basket=basket,
            product=product,
            defaults={'quantity': count}
        )

        # Если товар уже был в корзине → прибавляем количество
        if not created:
            item.quantity += count
            item.save()

        items = BasketItem.objects.filter(basket=basket).select_related('product')
        return Response(BasketItemSerializer(items, many=True).data)

    elif request.method == 'DELETE':
        product_id = request.data.get('id')
        remove_count = request.data.get('count', 1)

        if product_id:
            try:
                item = BasketItem.objects.get(basket=basket, product_id=product_id)
                item.quantity -= remove_count
                if item.quantity <= 0:
                    item.delete()
                else:
                    item.save()
            except BasketItem.DoesNotExist:
                pass
        else:
            BasketItem.objects.filter(basket=basket).delete()

        items = BasketItem.objects.filter(basket=basket).select_related('product')
        return Response(BasketItemSerializer(items, many=True).data)


# ─────────────────────────────────────────────────────────────
# ЛОГИКА ДЛЯ ГОСТЕЙ (СЕССИЯ)
# ─────────────────────────────────────────────────────────────
def _handle_session_cart(request):
    cart = request.session.get(SESSION_CART_KEY, {})  # { 'product_id': count, ... }

    if request.method == 'GET':
        if not cart:
            return Response([])
        products = Product.objects.filter(id__in=[int(pid) for pid in cart.keys()])
        result = [_format_product_for_cart(p, cart[str(p.id)]) for p in products]
        return Response(result)

    elif request.method == 'POST':
        product_id = request.data.get('id')
        count = request.data.get('count', 1)

        if not product_id:
            return Response({"error": "Product ID required"}, status=status.HTTP_400_BAD_REQUEST)
        if not Product.objects.filter(id=product_id).exists():
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        pid_str = str(product_id)
        cart[pid_str] = cart.get(pid_str, 0) + count
        request.session[SESSION_CART_KEY] = cart
        request.session.modified = True

        products = Product.objects.filter(id__in=[int(pid) for pid in cart.keys()])
        result = [_format_product_for_cart(p, cart[str(p.id)]) for p in products]
        return Response(result)

    elif request.method == 'DELETE':
        product_id = request.data.get('id')
        remove_count = request.data.get('count', 1)

        if product_id:
            pid_str = str(product_id)
            if pid_str in cart:
                cart[pid_str] -= remove_count
                if cart[pid_str] <= 0:
                    del cart[pid_str]
                request.session[SESSION_CART_KEY] = cart
                request.session.modified = True
        else:
            request.session.pop(SESSION_CART_KEY, None)

        if not cart:
            return Response([])
        products = Product.objects.filter(id__in=[int(pid) for pid in cart.keys()])
        result = [_format_product_for_cart(p, cart[str(p.id)]) for p in products]
        return Response(result)