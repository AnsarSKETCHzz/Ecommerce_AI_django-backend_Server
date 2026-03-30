from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Product(models.Model):
    """Product model equivalent to Express/Mongoose Product model."""
    
    CATEGORY_CHOICES = [
        ('Audio', 'Audio'),
        ('Laptops', 'Laptops'),
        ('Smartphones', 'Smartphones'),
        ('Tablets', 'Tablets'),
        ('Wearables', 'Wearables'),
        ('TVs', 'TVs'),
        ('Accessories', 'Accessories'),
        ('Gaming', 'Gaming'),
    ]
    
    BADGE_CHOICES = [
        ('Best Seller', 'Best Seller'),
        ('Top Rated', 'Top Rated'),
        ('New', 'New'),
        ('Hot', 'Hot'),
        ('Sale', 'Sale'),
        ('Premium', 'Premium'),
        ('Deal', 'Deal'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    original_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    discount = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    reviews = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    main_image = models.URLField(max_length=500)
    images = models.JSONField(default=list, help_text="List of image URLs")
    badge = models.CharField(max_length=20, choices=BADGE_CHOICES, null=True, blank=True)
    badge_color = models.CharField(max_length=20, null=True, blank=True)
    stock = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    sku = models.CharField(max_length=50, unique=True, blank=True)
    specifications = models.JSONField(default=dict, help_text="Product specifications as key-value pairs")
    features = models.JSONField(default=list, help_text="List of product features")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    tags = models.JSONField(default=list, help_text="List of product tags")
    brand = models.CharField(max_length=100, null=True, blank=True)
    weight = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dimensions = models.JSONField(default=dict, help_text="Product dimensions: {length, width, height}")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'price']),
            models.Index(fields=['rating']),
            models.Index(fields=['is_featured']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Auto-generate SKU if not provided
        if not self.sku:
            import uuid
            category_code = self.category[:3].upper()
            unique_id = str(uuid.uuid4())[:8].upper()
            self.sku = f"{category_code}-{unique_id}"
        super().save(*args, **kwargs)
    
    @property
    def discount_percentage(self):
        """Calculate discount percentage."""
        if self.original_price and self.original_price > self.price:
            return int(((self.original_price - self.price) / self.original_price) * 100)
        return self.discount
    
    @property
    def in_stock(self):
        """Check if product is in stock."""
        return self.stock > 0
    
    def update_stock(self, quantity):
        """Update product stock."""
        self.stock -= quantity
        if self.stock < 0:
            self.stock = 0
        self.save(update_fields=['stock'])
