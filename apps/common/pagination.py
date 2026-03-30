from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """Standard pagination with metadata."""
    page_size = 10
    page_size_query_param = 'limit'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'success': True,
            'data': data,
            'meta': {
                'pagination': {
                    'page': self.page.number,
                    'limit': self.get_page_size(self.request),
                    'total': self.page.paginator.count,
                    'pages': self.page.paginator.num_pages,
                    'has_more': self.page.has_next()
                }
            }
        })
