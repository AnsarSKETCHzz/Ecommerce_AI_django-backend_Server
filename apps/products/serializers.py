from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product model."""
    discount_percentage = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'category', 'price', 'original_price',
            'discount', 'discount_percentage', 'rating', 'reviews', 'main_image',
            'images', 'badge', 'badge_color', 'stock', 'in_stock', 'sku',
            'specifications', 'features', 'is_active', 'is_featured', 'tags',
            'brand', 'weight', 'dimensions', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'sku', 'created_at', 'updated_at']


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product lists."""
    discount_percentage = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'category', 'price', 'original_price',
            'discount_percentage', 'rating', 'reviews', 'main_image',
            'badge', 'badge_color', 'in_stock', 'sku'
        ]


class CategorySerializer(serializers.Serializer):
    """Serializer for category statistics."""
    name = serializers.CharField()
    product_count = serializers.IntegerField()
    min_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    max_price = serializers.DecimalField(max_digits=12, decimal_places=2)
