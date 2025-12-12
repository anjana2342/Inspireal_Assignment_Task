from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Extended user profile with role information"""
    ROLE_CHOICES = [
        ('buyer', 'Buyer'),
        ('supplier', 'Supplier'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class Listing(models.Model):
    """Product/service listings created by suppliers"""
    CATEGORY_CHOICES = [
        ('raw_material', 'Raw Material'),
        ('service', 'Service'),
        ('other', 'Other'),
    ]
    UNIT_CHOICES = [
        ('kg', 'Kilogram'),
        ('ton', 'Ton'),
        ('litre', 'Litre'),
    ]
    PRICING_MODE_CHOICES = [
        ('fixed', 'Fixed Price'),
        ('rfq_only', 'RFQ Only'),
    ]
    
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    name = models.CharField(max_length=100)
    description = models.TextField()
    quantity_available = models.IntegerField()
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    location_country = models.CharField(max_length=100)
    pricing_mode = models.CharField(max_length=10, choices=PRICING_MODE_CHOICES)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - {self.owner.username}"
    
    class Meta:
        ordering = ['-created_at']


class Request(models.Model):
    """Purchase/quote requests from buyers"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]
    
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='requests')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='buyer_requests')
    supplier = models.ForeignKey(User, on_delete=models.CASCADE, related_name='supplier_requests')
    requested_quantity = models.IntegerField()
    message = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='pending', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Request #{self.id} - {self.listing.name} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']