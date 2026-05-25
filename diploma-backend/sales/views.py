from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.core.paginator import Paginator
from .models import SaleItem
from products.serializers import ProductSerializer  

@api_view(['GET'])
@permission_classes([AllowAny])
def sales_api(request):
    """GET /api/sales - товары со скидками"""
    current_page = int(request.GET.get('currentPage', 1))
    limit = 20
    
    sale_items = SaleItem.objects.select_related('product').all()
    
    # Формируем ответ в формате Swagger
    items_data = []
    for sale_item in sale_items:
        product = sale_item.product
        items_data.append({
            'id': product.id,
            'title': product.title,
            'price': float(product.price),
            'salePrice': float(sale_item.sale_price),
            'dateFrom': sale_item.date_from,
            'dateTo': sale_item.date_to,
            'images': [
                {'src': img.image.url, 'alt': product.title}
                for img in product.images.all()[:1]
            ] if hasattr(product, 'images') else []
        })
    
    # Пагинация
    paginator = Paginator(items_data, limit)
    page = paginator.get_page(current_page)
    
    return Response({
        'items': page.object_list,
        'currentPage': current_page,
        'lastPage': paginator.num_pages
    })
