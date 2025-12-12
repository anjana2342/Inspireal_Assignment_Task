from django.contrib import admin
from .models import UserProfile, Listing, Request


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'category', 'pricing_mode', 'is_active', 'created_at')
    list_filter = ('category', 'pricing_mode', 'is_active', 'created_at')
    search_fields = ('name', 'owner__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'listing', 'buyer', 'supplier', 'status', 'requested_quantity', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('listing__name', 'buyer__username', 'supplier__username')
    readonly_fields = ('created_at', 'updated_at', 'supplier')
