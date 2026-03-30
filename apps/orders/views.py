from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Avg, Q
from django.shortcuts import get_object_or_404
from .models import Order, OrderItem
from .serializers import (
    OrderSerializer, OrderListSerializer, CreateOrderSerializer,
    UpdateOrderStatusSerializer, UpdatePaymentStatusSerializer,
    OrderStatsSerializer, OrderItemSerializer
)
from apps.products.models import Product
from apps.common.responses import success_response, error_response
from apps.common.permissions import IsAdminUser, IsOwnerOrAdmin


class OrderListCreateView(generics.ListCreateAPIView):
    """List all orders (admin) or create a new order."""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateOrderSerializer
        return OrderListSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            status_filter = self.request.query_params.get('status')
            payment_status = self.request.query_params.get('payment_status')
            queryset = Order.objects.all()
            
            if status_filter:
                queryset = queryset.filter(order_status=status_filter)
            if payment_status:
                queryset = queryset.filter(payment_status=payment_status)
            
            return queryset
        return Order.objects.filter(user=user)
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        
        # Add stats for admin
        if request.user.role == 'admin':
            total_sales = Order.objects.filter(payment_status='completed').aggregate(
                total=Sum('total_price')
            )['total'] or 0
            
            return success_response(
                data=serializer.data,
                message='Orders retrieved successfully',
                meta={'stats': {'total_sales': total_sales}}
            )
        
        return success_response(
            data=serializer.data,
            message='Orders retrieved successfully'
        )
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            shipping_street=data['shipping_address']['street'],
            shipping_city=data['shipping_address']['city'],
            shipping_state=data['shipping_address']['state'],
            shipping_zip_code=data['shipping_address']['zip_code'],
            shipping_country=data['shipping_address'].get('country', 'India'),
            payment_method=data['payment_info']['method'],
            notes=data.get('notes', '')
        )
        
        # Create order items and validate stock
        for item_data in data['order_items']:
            try:
                product = Product.objects.get(pk=item_data['product'], is_active=True)
            except Product.DoesNotExist:
                order.delete()
                return error_response(
                    message=f'Product not found: {item_data["product"]}',
                    status_code=404
                )
            
            if product.stock < item_data['quantity']:
                order.delete()
                return error_response(
                    message=f'Insufficient stock for {product.name}. Available: {product.stock}',
                    status_code=400
                )
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                name=product.name,
                image=product.main_image,
                price=product.price,
                quantity=item_data['quantity']
            )
            
            # Update product stock
            product.update_stock(item_data['quantity'])
        
        # Calculate order totals
        order.calculate_totals()
        
        # Return full order data
        order_serializer = OrderSerializer(order)
        return success_response(
            data=order_serializer.data,
            message='Order created successfully',
            status_code=status.HTTP_201_CREATED
        )


class OrderDetailView(generics.RetrieveAPIView):
    """Retrieve order details."""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
    lookup_field = 'pk'
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Order.objects.all()
        return Order.objects.filter(user=user)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(
            data=serializer.data,
            message='Order retrieved successfully'
        )


class MyOrdersView(generics.ListAPIView):
    """Get logged in user's orders."""
    serializer_class = OrderListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message='Orders retrieved successfully'
        )


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def update_order_status(request, pk):
    """Update order status (Admin only)."""
    order = get_object_or_404(Order, pk=pk)
    
    serializer = UpdateOrderStatusSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    new_status = serializer.validated_data['status']
    note = serializer.validated_data.get('note', '')
    
    # Validate status transition
    valid_transitions = {
        'pending': ['processing', 'cancelled'],
        'processing': ['shipped', 'cancelled'],
        'shipped': ['delivered'],
        'delivered': [],
        'cancelled': []
    }
    
    if new_status not in valid_transitions.get(order.order_status, []):
        return error_response(
            message=f'Cannot change status from {order.order_status} to {new_status}',
            status_code=400
        )
    
    order.update_status(new_status, note)
    
    # Restore stock if cancelled
    if new_status == 'cancelled':
        for item in order.items.all():
            if item.product:
                item.product.stock += item.quantity
                item.product.save(update_fields=['stock'])
    
    order_serializer = OrderSerializer(order)
    return success_response(
        data=order_serializer.data,
        message='Order status updated successfully'
    )


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def update_payment_status(request, pk):
    """Update payment status (Admin only)."""
    order = get_object_or_404(Order, pk=pk)
    
    serializer = UpdatePaymentStatusSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    status = serializer.validated_data['status']
    transaction_id = serializer.validated_data.get('transaction_id')
    
    if status == 'completed':
        order.process_payment(transaction_id)
    else:
        order.payment_status = status
        order.save(update_fields=['payment_status'])
    
    order_serializer = OrderSerializer(order)
    return success_response(
        data=order_serializer.data,
        message='Payment status updated successfully'
    )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def cancel_order(request, pk):
    """Cancel order (User can cancel their own pending/processing orders)."""
    order = get_object_or_404(Order, pk=pk)
    
    # Check authorization
    if request.user != order.user and request.user.role != 'admin':
        return error_response(
            message='Not authorized to cancel this order',
            status_code=403
        )
    
    # Check if order can be cancelled
    if order.order_status not in ['pending', 'processing']:
        return error_response(
            message='Order cannot be cancelled at this stage',
            status_code=400
        )
    
    # Restore product stock
    for item in order.items.all():
        if item.product:
            item.product.stock += item.quantity
            item.product.save(update_fields=['stock'])
    
    reason = request.data.get('reason', 'Cancelled by user')
    order.update_status('cancelled', reason)
    
    order_serializer = OrderSerializer(order)
    return success_response(
        data=order_serializer.data,
        message='Order cancelled successfully'
    )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def order_stats(request):
    """Get order statistics (Admin only)."""
    from django.utils import timezone
    from datetime import timedelta
    
    # Overall stats
    overall_stats = Order.objects.aggregate(
        total_orders=Count('id'),
        total_revenue=Sum('total_price', filter=Q(payment_status='completed')),
        avg_order_value=Avg('total_price')
    )
    
    # Status breakdown
    status_stats = Order.objects.values('order_status').annotate(
        count=Count('id')
    )
    
    # Monthly revenue (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_revenue = Order.objects.filter(
        payment_status='completed',
        created_at__gte=six_months_ago
    ).extra(
        select={'month': "DATE_TRUNC('month', created_at)"}
    ).values('month').annotate(
        revenue=Sum('total_price'),
        orders=Count('id')
    ).order_by('month')
    
    return success_response(
        data={
            'overall': {
                'total_orders': overall_stats['total_orders'] or 0,
                'total_revenue': overall_stats['total_revenue'] or 0,
                'avg_order_value': overall_stats['avg_order_value'] or 0
            },
            'by_status': {stat['order_status']: stat['count'] for stat in status_stats},
            'monthly_revenue': list(monthly_revenue)
        },
        message='Order statistics retrieved successfully'
    )
