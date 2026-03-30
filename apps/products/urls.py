from django.urls import path
from .views import (
    ProductListCreateView, ProductDetailView, ProductByCategoryView,
    FeaturedProductsView, categories_view, search_products_view, update_stock_view
)

urlpatterns = [
    # Product CRUD
    path('', ProductListCreateView.as_view(), name='product-list-create'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    
    # Product filters
    path('category/<str:category>/', ProductByCategoryView.as_view(), name='product-by-category'),
    path('featured/list/', FeaturedProductsView.as_view(), name='featured-products'),
    path('categories/all/', categories_view, name='categories'),
    path('search/', search_products_view, name='search-products'),
    
    # Admin operations
    path('<int:pk>/stock/', update_stock_view, name='update-stock'),
]
