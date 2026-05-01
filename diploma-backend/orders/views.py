from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Order, OrderItem
from basket.models import Basket, BasketItem
from .serializers import OrderSerializer



def get_or_create_basket(request):

    if request.user.is_authenticated:
        basket, created = Basket.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        basket, created = Basket.objects.get_or_create(session_key=session_key)
    return basket


@api_view(['GET', 'POST'])
def orders_api(request):
    if request.method == 'GET':
        if request.user.is_authenticated:
            orders = Order.objects.filter(user=request.user)
        else:
            orders = Order.objects.none()
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        from products.models import Product
        import logging
        logger = logging.getLogger(__name__)

        logger.info(f"REQUEST DATA: {request.data}")
        logger.info(f"REQUEST TYPE: {type(request.data)}")

        basket_data = request.data

        if not basket_data or len(basket_data) == 0:
            logger.error("BASKET EMPTY")
            return Response({"error": "Basket is empty"}, status=status.HTTP_400_BAD_REQUEST)

        total_cost = 0
        for item_data in basket_data:
            product_id = item_data.get('id')
            count = item_data.get('count', 1)
            try:
                product = Product.objects.get(id=product_id)
                total_cost += float(product.price) * count
            except Product.DoesNotExist:
                pass

        if total_cost == 0:
            return Response({"error": "Invalid basket data"}, status=status.HTTP_400_BAD_REQUEST)

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            fullName=request.user.get_full_name() if request.user.is_authenticated else "Guest",
            email=request.user.email if request.user.is_authenticated else "",
            phone="",
            deliveryType="free",
            paymentType="online",
            totalCost=total_cost,
            status="new",
            city="Moscow",
            address="Home"
        )

        for item_data in basket_data:
            product_id = item_data.get('id')
            count = item_data.get('count', 1)
            try:
                product = Product.objects.get(id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    title=product.title,
                    price=product.price,
                    total_price=float(product.price) * count,
                    count=count,
                    category=product.category.id,
                    date=product.date,
                    description=product.description,
                    fullDescription=product.full_description,
                    freeDelivery=product.free_delivery
                )
            except Product.DoesNotExist:
                pass

        try:
            basket = get_or_create_basket(request)
            basket.items.all().delete()
        except:
            pass

        logger.info(f"CREATED ORDER ID: {order.id}")

        # Возвращаем orderId
        response_data = {"orderId": order.id}
        logger.info(f"RESPONSE: {response_data}")

        return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
def order_detail_api(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        # Подтверждение заказа (оплата)
        order.status = 'paid'  # Или 'accepted'
        order.save()

        # Возвращаем orderId для перехода на страницу оплаты
        return Response({"orderId": order.id}, status=status.HTTP_200_OK)


@api_view(['POST'])
def payment_api(request, order_id):
    """
    Обработка оплаты заказа (соответствует Swagger /payment/{id})
    """
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

    # Получаем данные карты из запроса
    card_number = request.data.get('number')
    card_name = request.data.get('name')
    card_month = request.data.get('month')
    card_year = request.data.get('year')
    card_code = request.data.get('code')

    # Простая валидация
    if not all([card_number, card_name, card_month, card_year, card_code]):
        return Response({"error": "All fields are required"}, status=status.HTTP_400_BAD_REQUEST)


    # Для демо просто меняем статус на 'paid'
    order.status = 'paid'
    order.save()

    # Возвращаем успешный ответ
    return Response({
        "success": True,
        "orderId": order.id,
        "status": order.status
    }, status=status.HTTP_200_OK)