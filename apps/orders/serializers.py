from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory
from apps.products.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model."""
    total = serializers.ReadOnlyField()
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'name', 'image', 'price', 'quantity', 'total']


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    """Serializer for OrderStatusHistory model."""
    
    class Meta:
        model = OrderStatusHistory
        fields = ['status', 'timestamp', 'note']


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model."""
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'order_status', 'shipping_street', 'shipping_city',
            'shipping_state', 'shipping_zip_code', 'shipping_country',
            'payment_method', 'payment_status', 'payment_transaction_id', 'payment_paid_at',
            'items_price', 'tax_price', 'shipping_price', 'total_price',
            'tracking_number', 'delivered_at', 'notes', 'items', 'status_history',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'items_price', 'tax_price', 'shipping_price', 'total_price', 'created_at', 'updated_at']


class OrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for order lists."""
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_status', 'payment_status', 'total_price',
            'items_count', 'created_at'
        ]
    
    def get_items_count(self, obj):
        return obj.items.count()


class CreateOrderItemSerializer(serializers.Serializer):
    """Serializer for creating order items."""
    product = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class CreateOrderSerializer(serializers.Serializer):
    """Serializer for creating orders."""
    order_items = CreateOrderItemSerializer(many=True)
    shipping_address = serializers.DictField()
    payment_info = serializers.DictField()
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_order_items(self, value):
        if not value:
            raise serializers.ValidationError("Order must contain at least one item.")
        return value
    
    def validate_shipping_address(self, value):
        required_fields = ['street', 'city', 'state', 'zip_code']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"{field} is required in shipping address.")
        return value
    
    def validate_payment_info(self, value):
        if 'method' not in value:
            raise serializers.ValidationError("Payment method is required.")
        valid_methods = ['card', 'upi', 'cod', 'wallet']
        if value['method'] not in valid_methods:
            raise serializers.ValidationError(f"Invalid payment method. Must be one of: {valid_methods}")
        return value


class UpdateOrderStatusSerializer(serializers.Serializer):
    """Serializer for updating order status."""
    status = serializers.ChoiceField(choices=Order.STATUS_CHOICES)
    note = serializers.CharField(required=False, allow_blank=True)


class UpdatePaymentStatusSerializer(serializers.Serializer):
    """Serializer for updating payment status."""
    status = serializers.ChoiceField(choices=Order.PAYMENT_STATUS_CHOICES)
    transaction_id = serializers.CharField(required=False, allow_blank=True)


class OrderStatsSerializer(serializers.Serializer):
    """Serializer for order statistics."""
    total_orders = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    avg_order_value = serializers.DecimalField(max_digits=12, decimal_places=2)
