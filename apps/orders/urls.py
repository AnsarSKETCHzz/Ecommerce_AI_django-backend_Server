from django.urls import path
from .views import (
    OrderListCreateView, OrderDetailView, MyOrdersView,
    update_order_status, update_payment_status, cancel_order, order_stats
)

urlpatterns = [
    # User order endpoints
    path('my-orders/', MyOrdersView.as_view(), name='my-orders'),
    path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/cancel/', cancel_order, name='cancel-order'),
    
    # Admin endpoints
    path('', OrderListCreateView.as_view(), name='order-list-create'),
    path('<int:pk>/status/', update_order_status, name='update-order-status'),
    path('<int:pk>/payment/', update_payment_status, name='update-payment-status'),
    path('stats/overview/', order_stats, name='order-stats'),
]
