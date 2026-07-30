from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

class CustomCatalogPagination(PageNumberPagination):
    page_size = 10  # Сколько товаров на странице по умолчанию
    page_size_query_param = 'limit'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'items': data,                # Сам список товаров
            'currentPage': self.page.number, # Текущая страница
            'lastPage': self.page.paginator.num_pages # Всего страниц
        })