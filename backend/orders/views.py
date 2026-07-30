from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db import transaction
from .models import Order, OrderItem
from basket.models import Basket
from products.models import Product


@api_view(['POST'])
@permission_classes([AllowAny])
def orders_api(request):
    """Создание заказа + возврат данных """
    data = request.data
    
    # 1. Разбор входных данных
    if isinstance(data, list):
        items_payload = data
        form_data = {}
    elif isinstance(data, dict):
        items_payload = data.get('items', [])
        form_data = data
    else:
        items_payload = []
        form_data = {}
    
    # 2. Данные пользователя
    if request.user.is_authenticated:
        user = request.user
        full_name = form_data.get('fullName') or f"{user.first_name} {user.last_name}".strip() or user.username
        email = form_data.get('email') or user.email
        phone = form_data.get('phone')
        city = form_data.get('city')
        address = form_data.get('address')
        
        if hasattr(user, 'profile'):
            phone = phone or getattr(user.profile, 'phone', None)
            city = city or getattr(user.profile, 'city', None)
            address = address or getattr(user.profile, 'address', None)
    else:
        full_name = form_data.get('fullName')
        email = form_data.get('email')
        phone = form_data.get('phone')
        city = form_data.get('city')
        address = form_data.get('address')
    
    delivery_type = form_data.get('deliveryType', 'free')
    payment_type = form_data.get('paymentType', 'online')
    
    full_name = full_name or "Гость"
    email = email or ""
    phone = phone or ""
    city = city or ""
    address = address or ""
    
    # 3. Сбор товаров и сумма
    cart_items = []
    total_price = 0.0
    
    if request.user.is_authenticated:
        basket = Basket.objects.filter(user=request.user).first()
        if not basket or not basket.items.exists():
            return Response({"error": "Корзина пуста"}, status=status.HTTP_400_BAD_REQUEST)
        for item in basket.items.select_related('product'):
            cart_items.append({'product': item.product, 'quantity': item.quantity})
            total_price += float(item.product.price) * item.quantity
    else:
        if items_payload:
            product_ids = [int(i.get('id')) for i in items_payload if i.get('id')]
            products = Product.objects.filter(id__in=product_ids)
            for product in products:
                item_data = next((i for i in items_payload if int(i.get('id', 0)) == product.id), {})
                qty = item_data.get('count', 1)
                cart_items.append({'product': product, 'quantity': qty})
                total_price += float(product.price) * qty
        else:
            session_cart = request.session.get('user_cart', {})
            if not session_cart:
                return Response({"error": "Корзина пуста"}, status=status.HTTP_400_BAD_REQUEST)
            product_ids = [int(pid) for pid in session_cart.keys()]
            products = Product.objects.filter(id__in=product_ids)
            for product in products:
                qty = session_cart.get(str(product.id), 1)
                cart_items.append({'product': product, 'quantity': qty})
                total_price += float(product.price) * qty

    # 4. Создание заказа
    with transaction.atomic():
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            fullName=full_name,
            email=email,
            phone=phone,
            city=city,
            address=address,
            deliveryType=delivery_type,
            paymentType=payment_type,
            totalCost=round(total_price, 2),
            status='new'
        )

        for item in cart_items:
            product = item['product']
            qty = item['quantity']
            price = product.price
            item_total = float(price) * qty
            category_id = product.category.id if product.category else 0

            OrderItem.objects.create(
                order=order,
                product=product,
                title=product.title,
                price=price,
                total_price=item_total,
                count=qty,
                category=category_id,
                date=product.date,
                description=product.description or '',
                fullDescription=getattr(product, 'full_description', '') or getattr(product, 'description', '') or '',
                freeDelivery=product.free_delivery
            )

        # Очистка корзины
        if request.user.is_authenticated:
            basket.items.all().delete()
        else:
            request.session.pop('user_cart', None)

    
    # Собираем товары для ответа
    products_data = []
    for item in order.products.all():
        products_data.append({
            'id': item.id,
            'title': item.title,
            'description': item.description or '',
            'shortDescription': item.description or '',
            'price': float(item.price),
            'count': int(item.count),
            'total_price': float(item.total_price),
            'image': item.product.images.first().image.url if (item.product and item.product.images.exists()) else ''
        })

    return Response({
        'id': order.id,
        'orderId': order.id,
        'fullName': order.fullName,
        'email': order.email,
        'phone': order.phone,
        'city': order.city,
        'address': order.address,
        'deliveryType': order.deliveryType,
        'paymentType': order.paymentType,
        'totalCost': float(order.totalCost),
        'status': order.status,
        'createdAt': order.created_at.isoformat(),
        'paymentError': '',
        'items': products_data,
        'products': products_data,  
    }, status=status.HTTP_201_CREATED)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def order_detail_api(request, order_id):
    """Детали заказа"""
    try:
        order = Order.objects.prefetch_related('products').get(id=order_id)
        
        products_data = []
        for item in order.products.all():
            products_data.append({
                'id': item.id,
                'title': item.title,
                'description': item.description or '',
                'shortDescription': item.description or '',  
                'price': float(item.price),
                'count': int(item.count), 
                'total_price': float(item.total_price),
                'image': item.product.images.first().image.url if (item.product and item.product.images.exists()) else ''
            })
        
        return Response({
            'id': order.id,
            'orderId': order.id,
            'fullName': order.fullName,
            'email': order.email,
            'phone': order.phone,
            'city': order.city,
            'address': order.address,
            'deliveryType': order.deliveryType,
            'paymentType': order.paymentType,
            'totalCost': float(order.totalCost),
            'status': order.status,
            'createdAt': order.created_at.isoformat(),
            'paymentError': '',
            'items': products_data,
            'products': products_data,  
        })
    
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def payment_api(request, order_id):
    """Оплата заказа"""
    try:
        order = Order.objects.get(id=order_id)
        order.status = 'paid'
        order.save()
        return Response({"orderId": order.id, "status": "success"})
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
