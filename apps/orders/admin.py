from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total']


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['timestamp']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'order_status', 'payment_status', 'total_price', 'created_at']
    list_filter = ['order_status', 'payment_status', 'payment_method', 'created_at']
    search_fields = ['user__email', 'id', 'tracking_number']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'items_price', 'tax_price', 'shipping_price', 'total_price']
    
    fieldsets = (
        ('Order Information', {
            'fields': ('user', 'order_status', 'tracking_number')
        }),
        ('Shipping Address', {
            'fields': ('shipping_street', 'shipping_city', 'shipping_state', 'shipping_zip_code', 'shipping_country')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'payment_status', 'payment_transaction_id', 'payment_paid_at')
        }),
        ('Pricing', {
            'fields': ('items_price', 'tax_price', 'shipping_price', 'total_price')
        }),
        ('Additional', {
            'fields': ('notes', 'delivered_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [OrderItemInline, OrderStatusHistoryInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'name', 'price', 'quantity', 'total']
    list_filter = ['order__order_status']
    search_fields = ['name', 'order__id']


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'status', 'timestamp']
    list_filter = ['status', 'timestamp']
    ordering = ['-timestamp']
