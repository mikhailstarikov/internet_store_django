from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Basket, BasketItem
from .serializers import BasketItemSerializer
from products.models import Product


def get_or_create_basket(request):
    """Получает или создаёт корзину для пользователя или сессии"""
    if request.user.is_authenticated:
        basket, created = Basket.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        basket, created = Basket.objects.get_or_create(session_key=session_key)
    return basket


@api_view(['GET', 'POST', 'DELETE'])
def basket_api(request):
    """
    Работа с корзиной (соответствует Swagger /basket)
    """
    basket = get_or_create_basket(request)

    # GET: Просто отдаем список
    if request.method == 'GET':
        items = basket.items.all()
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # POST: Добавляем или изменяем количество
    elif request.method == 'POST':
        product_id = request.data.get('id')
        quantity = request.data.get('count', 1)

        if not product_id:
            return Response({'error': 'id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        # Если товар уже есть в корзине
        if BasketItem.objects.filter(basket=basket, product=product).exists():
            basket_item = BasketItem.objects.get(basket=basket, product=product)
            # Добавляем количество (может быть отрицательным, если фронтенд шлет -1)
            basket_item.quantity += quantity

            # Если количество стало 0 или меньше — удаляем товар из корзины
            if basket_item.quantity <= 0:
                basket_item.delete()
            else:
                basket_item.save()
        else:
            # Если товара нет — создаем (только если quantity > 0)
            if quantity > 0:
                BasketItem.objects.create(basket=basket, product=product, quantity=quantity)

        items = basket.items.all()
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # DELETE: Удаляем полностью или вычитаем количество
    elif request.method == 'DELETE':
        product_id = request.data.get('id')
        # Фронтенд может прислать count, чтобы убрать конкретное кол-во,
        # или не прислать (тогда удаляем всё).
        count_to_remove = request.data.get('count')

        if not product_id:
            return Response({'error': 'id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product = Product.objects.get(id=product_id)
            basket_item = BasketItem.objects.get(basket=basket, product=product)

            if count_to_remove is not None:
                # Если прислали count — вычитаем его
                basket_item.quantity -= count_to_remove
                if basket_item.quantity <= 0:
                    basket_item.delete()
                else:
                    basket_item.save()
            else:
                # Если count не прислали — удаляем товар целиком
                basket_item.delete()

        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        except BasketItem.DoesNotExist:
            return Response({'error': 'Item not in basket'}, status=status.HTTP_404_NOT_FOUND)

        items = basket.items.all()
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)