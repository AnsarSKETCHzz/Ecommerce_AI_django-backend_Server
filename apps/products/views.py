from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Min, Max, Count, Q
from .models import Product
from .serializers import ProductSerializer, ProductListSerializer, CategorySerializer
from .filters import ProductFilter
from apps.common.responses import success_response, error_response
from apps.common.permissions import IsAdminUser


class ProductListCreateView(generics.ListCreateAPIView):
    """List all products or create a new product."""
    queryset = Product.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = ProductFilter
    ordering_fields = ['price', 'rating', 'created_at', 'name']
    ordering = ['-created_at']
    search_fields = ['name', 'description']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductSerializer
        return ProductListSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message='Products retrieved successfully'
        )
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        
        return success_response(
            data=ProductSerializer(product).data,
            message='Product created successfully',
            status_code=status.HTTP_201_CREATED
        )


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a product."""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    lookup_field = 'pk'
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsAdminUser()]
        return [AllowAny()]
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(
            data=serializer.data,
            message='Product retrieved successfully'
        )
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return success_response(
            data=serializer.data,
            message='Product updated successfully'
        )
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Soft delete - set is_active to False
        instance.is_active = False
        instance.save()
        
        return success_response(message='Product deleted successfully')


class ProductByCategoryView(generics.ListAPIView):
    """Get products by category."""
    serializer_class = ProductListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ProductFilter
    ordering_fields = ['price', 'rating', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        category = self.kwargs.get('category')
        return Product.objects.filter(category=category, is_active=True)
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message='Products retrieved successfully'
        )


class FeaturedProductsView(generics.ListAPIView):
    """Get featured products."""
    serializer_class = ProductListSerializer
    
    def get_queryset(self):
        limit = self.request.query_params.get('limit', 8)
        return Product.objects.filter(is_featured=True, is_active=True).order_by('-rating')[:int(limit)]
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message='Featured products retrieved successfully'
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def categories_view(request):
    """Get all categories with product counts."""
    categories = Product.objects.filter(is_active=True).values('category').annotate(
        product_count=Count('id'),
        min_price=Min('price'),
        max_price=Max('price')
    ).order_by('category')
    
    data = [
        {
            'name': cat['category'],
            'product_count': cat['product_count'],
            'price_range': {
                'min': cat['min_price'],
                'max': cat['max_price']
            }
        }
        for cat in categories
    ]
    
    return success_response(data=data, message='Categories retrieved successfully')


@api_view(['GET'])
@permission_classes([AllowAny])
def search_products_view(request):
    """Search products."""
    query = request.query_params.get('q', '')
    if not query:
        return error_response(message='Search query is required', status_code=400)
    
    products = Product.objects.filter(
        Q(name__icontains=query) | Q(description__icontains=query),
        is_active=True
    )
    
    # Paginate
    page = request.query_params.get('page', 1)
    page_size = request.query_params.get('limit', 10)
    
    from django.core.paginator import Paginator
    paginator = Paginator(products, page_size)
    page_obj = paginator.get_page(page)
    
    serializer = ProductListSerializer(page_obj.object_list, many=True)
    
    return success_response(
        data=serializer.data,
        message='Search results',
        meta={
            'pagination': {
                'page': page_obj.number,
                'limit': int(page_size),
                'total': paginator.count,
                'pages': paginator.num_pages,
                'has_more': page_obj.has_next()
            }
        }
    )


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def update_stock_view(request, pk):
    """Update product stock (Admin only)."""
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return error_response(message='Product not found', status_code=404)
    
    quantity = request.data.get('quantity')
    if quantity is None:
        return error_response(message='Quantity is required', status_code=400)
    
    try:
        quantity = int(quantity)
    except ValueError:
        return error_response(message='Quantity must be a number', status_code=400)
    
    product.stock = quantity
    product.save(update_fields=['stock'])
    
    return success_response(
        data={
            'product_id': product.id,
            'stock': product.stock,
            'in_stock': product.in_stock
        },
        message='Stock updated successfully'
    )
