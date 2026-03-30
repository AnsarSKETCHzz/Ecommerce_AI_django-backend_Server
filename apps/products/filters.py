import django_filters
from django.db.models import Q
from .models import Product


class ProductFilter(django_filters.FilterSet):
    """Filter set for Product model."""
    
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    category = django_filters.CharFilter(field_name='category')
    featured = django_filters.BooleanFilter(field_name='is_featured')
    badge = django_filters.CharFilter(field_name='badge')
    search = django_filters.CharFilter(method='filter_search')
    in_stock = django_filters.BooleanFilter(method='filter_in_stock')
    
    class Meta:
        model = Product
        fields = ['category', 'badge', 'is_active']
    
    def filter_search(self, queryset, name, value):
        """Search in name and description."""
        return queryset.filter(
            Q(name__icontains=value) | Q(description__icontains=value)
        )
    
    def filter_in_stock(self, queryset, name, value):
        """Filter by stock availability."""
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)
