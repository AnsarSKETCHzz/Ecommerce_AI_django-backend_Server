from django.db import models
from django.core.validators import MinValueValidator
from django.db.models import Sum, F


class Order(models.Model):
    """Order model equivalent to Express/Mongoose Order model."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('card', 'Card'),
        ('upi', 'UPI'),
        ('cod', 'Cash on Delivery'),
        ('wallet', 'Wallet'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='orders')
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Shipping address
    shipping_street = models.CharField(max_length=255)
    shipping_city = models.CharField(max_length=100)
    shipping_state = models.CharField(max_length=100)
    shipping_zip_code = models.CharField(max_length=20)
    shipping_country = models.CharField(max_length=100, default='India')
    
    # Payment info
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_transaction_id = models.CharField(max_length=255, null=True, blank=True)
    payment_paid_at = models.DateTimeField(null=True, blank=True)
    
    # Pricing
    items_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Order tracking
    tracking_number = models.CharField(max_length=100, null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['order_status']),
            models.Index(fields=['payment_status']),
        ]
    
    def __str__(self):
        return f"Order #{self.id} - {self.user.email}"
    
    def calculate_totals(self):
        """Calculate order totals based on items."""
        items_total = self.items.aggregate(
            total=Sum(F('price') * F('quantity'))
        )['total'] or 0
        
        self.items_price = items_total
        self.tax_price = items_total * 0.18  # 18% GST
        self.shipping_price = 0 if items_total > 500 else 50
        self.total_price = self.items_price + self.tax_price + self.shipping_price
        self.save(update_fields=['items_price', 'tax_price', 'shipping_price', 'total_price'])
    
    def update_status(self, new_status, note=''):
        """Update order status and add to history."""
        old_status = self.order_status
        self.order_status = new_status
        
        if new_status == 'delivered':
            from django.utils import timezone
            self.delivered_at = timezone.now()
        
        self.save()
        
        # Create status history entry
        OrderStatusHistory.objects.create(
            order=self,
            status=new_status,
            note=note or f'Status changed from {old_status} to {new_status}'
        )
    
    def process_payment(self, transaction_id):
        """Process payment for the order."""
        from django.utils import timezone
        self.payment_status = 'completed'
        self.payment_transaction_id = transaction_id
        self.payment_paid_at = timezone.now()
        self.save(update_fields=['payment_status', 'payment_transaction_id', 'payment_paid_at'])


class OrderItem(models.Model):
    """Order item model equivalent to Express Order orderItems array."""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=100)  # Snapshot of product name
    image = models.URLField(max_length=500)  # Snapshot of product image
    price = models.DecimalField(max_digits=12, decimal_places=2)  # Snapshot of product price
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    
    class Meta:
        db_table = 'order_items'
    
    def __str__(self):
        return f"{self.name} x {self.quantity}"
    
    @property
    def total(self):
        return self.price * self.quantity


class OrderStatusHistory(models.Model):
    """Order status history model."""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.TextField(null=True, blank=True)
    
    class Meta:
        db_table = 'order_status_history'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.order.id} - {self.status} at {self.timestamp}"
