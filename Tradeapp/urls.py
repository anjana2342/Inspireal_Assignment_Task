from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Supplier - Listings
    path('listings/', views.supplier_listings, name='supplier_listings'),
    path('listings/create/', views.create_listing, name='create_listing'),
    path('listings/<int:listing_id>/edit/', views.edit_listing, name='edit_listing'),
    path('listings/<int:listing_id>/delete/', views.delete_listing, name='delete_listing'),
    
    # Buyer - Browse Listings
    path('browse/', views.browse_listings, name='browse_listings'),
    path('listings/<int:listing_id>/', views.listing_detail, name='listing_detail'),
    
    # Requests
    path('requests/supplier/', views.supplier_requests, name='supplier_requests'),
    path('requests/buyer/', views.buyer_requests, name='buyer_requests'),
    path('requests/<int:request_id>/accept/', views.accept_request, name='accept_request'),
    path('requests/<int:request_id>/reject/', views.reject_request, name='reject_request'),
]
