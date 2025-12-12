from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from django.views.decorators.http import require_http_methods

from .forms import SignUpForm, ListingForm, PurchaseRequestForm, QuoteRequestForm
from .models import UserProfile, Listing, Request


# ============= Authentication Views =============

def signup(request):
    """User signup view with role selection"""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()

            # 🔥 IMPORTANT: Create profile automatically (guard against form.save not creating it)
            role = form.cleaned_data.get('role')
            if role:
                UserProfile.objects.get_or_create(user=user, defaults={'role': role})

            login(request, user)
            messages.success(request, f"Welcome {user.username}! Your account has been created.")
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'registration/login.html')


@login_required(login_url='login')
def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    """Dashboard view - redirects based on user role"""
    try:
        profile = request.user.profile
        if profile.role == 'supplier':
            return redirect('supplier_listings')
        else:
            return redirect('browse_listings')
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found. Please contact support.")
        return redirect('login')


# ============= Supplier Listing Views =============

@login_required(login_url='login')
def supplier_listings(request):
    """View all listings created by the current supplier"""
    try:
        profile = request.user.profile
        if profile.role != 'supplier':
            messages.error(request, "Only suppliers can access this page.")
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    listings = Listing.objects.filter(owner=request.user)
    return render(request, 'listings/supplier_listings.html', {
        'listings': listings,
        'page_title': 'My Listings'
    })


@login_required(login_url='login')
def create_listing(request):
    """Create a new listing (suppliers only)"""
    try:
        profile = request.user.profile
        if profile.role != 'supplier':
            messages.error(request, "Only suppliers can create listings.")
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    if request.method == 'POST':
        form = ListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            messages.success(request, f"Listing '{listing.name}' created successfully!")
            return redirect('supplier_listings')
    else:
        form = ListingForm()
    
    return render(request, 'listings/create.html', {
        'form': form,
        'page_title': 'Create New Listing'
    })


@login_required(login_url='login')
def edit_listing(request, listing_id):
    """Edit an existing listing (suppliers only)"""
    listing = get_object_or_404(Listing, id=listing_id)
    
    if listing.owner != request.user:
        messages.error(request, "You can only edit your own listings.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, f"Listing '{listing.name}' updated successfully!")
            return redirect('supplier_listings')
    else:
        form = ListingForm(instance=listing)
    
    return render(request, 'listings/edit.html', {
        'form': form,
        'listing': listing,
        'page_title': f'Edit: {listing.name}'
    })


@login_required(login_url='login')
@require_http_methods(["POST"])
def delete_listing(request, listing_id):
    """Delete a listing (suppliers only)"""
    listing = get_object_or_404(Listing, id=listing_id)
    
    if listing.owner != request.user:
        messages.error(request, "You can only delete your own listings.")
        return redirect('dashboard')
    
    listing_name = listing.name
    listing.delete()
    messages.success(request, f"Listing '{listing_name}' deleted successfully!")
    return redirect('supplier_listings')


# ============= Buyer Listing Views =============

@login_required(login_url='login')
def browse_listings(request):
    """Browse all active listings (buyers)"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    listings = Listing.objects.filter(is_active=True).exclude(owner=request.user)
    category = request.GET.get('category')
    
    if category:
        listings = listings.filter(category=category)
    
    categories = Listing.CATEGORY_CHOICES
    
    return render(request, 'listings/list_all.html', {
        'listings': listings,
        'categories': categories,
        'selected_category': category,
        'page_title': 'Browse Listings',
        'user_role': profile.role
    })


@login_required(login_url='login')
def listing_detail(request, listing_id):
    """View details of a specific listing"""
    listing = get_object_or_404(Listing, id=listing_id)
    
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    # Check if buyer already requested this listing
    existing_request = Request.objects.filter(
        listing=listing,
        buyer=request.user
    ).first()
    
    # Determine which form to show
    form = None
    if profile.role == 'buyer' and request.user != listing.owner:
        if request.method == 'POST':
            if listing.pricing_mode == 'fixed':
                form = PurchaseRequestForm(request.POST)
            else:
                form = QuoteRequestForm(request.POST)
            
            if form.is_valid():
                new_request = form.save(commit=False)
                new_request.listing = listing
                new_request.buyer = request.user
                new_request.supplier = listing.owner
                
                # Calculate total amount for fixed pricing
                if listing.pricing_mode == 'fixed':
                    new_request.total_amount = new_request.requested_quantity * listing.unit_price
                
                new_request.save()
                messages.success(request, "Your request has been sent to the supplier!")
                return redirect('browse_listings')
        else:
            if listing.pricing_mode == 'fixed':
                form = PurchaseRequestForm()
            else:
                form = QuoteRequestForm()
    
    return render(request, 'listings/listing_detail.html', {
        'listing': listing,
        'form': form,
        'user_role': profile.role,
        'existing_request': existing_request,
        'page_title': listing.name
    })


# ============= Request Management Views =============

@login_required(login_url='login')
def supplier_requests(request):
    """View all requests received by supplier"""
    try:
        profile = request.user.profile
        if profile.role != 'supplier':
            messages.error(request, "Only suppliers can view requests.")
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    # Get all requests for this supplier's listings
    requests = Request.objects.filter(supplier=request.user).order_by('-created_at')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        requests = requests.filter(status=status_filter)
    
    statuses = Request.STATUS_CHOICES
    
    return render(request, 'supplier/requests.html', {
        'requests': requests,
        'statuses': statuses,
        'selected_status': status_filter,
        'page_title': 'Manage Requests'
    })


@login_required(login_url='login')
def accept_request(request, request_id):
    """Accept a buyer request"""
    buyer_request = get_object_or_404(Request, id=request_id)
    
    if buyer_request.supplier != request.user:
        messages.error(request, "You can only manage your own requests.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        buyer_request.status = 'accepted'
        buyer_request.save()
        messages.success(request, f"Request from {buyer_request.buyer.username} accepted!")
        return redirect('supplier_requests')
    
    return render(request, 'supplier/confirm_request.html', {
        'request_obj': buyer_request,
        'action': 'accept',
        'page_title': 'Accept Request'
    })


@login_required(login_url='login')
def reject_request(request, request_id):
    """Reject a buyer request"""
    buyer_request = get_object_or_404(Request, id=request_id)
    
    if buyer_request.supplier != request.user:
        messages.error(request, "You can only manage your own requests.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        buyer_request.status = 'rejected'
        buyer_request.save()
        messages.success(request, f"Request from {buyer_request.buyer.username} rejected!")
        return redirect('supplier_requests')
    
    return render(request, 'supplier/confirm_request.html', {
        'request_obj': buyer_request,
        'action': 'reject',
        'page_title': 'Reject Request'
    })


@login_required(login_url='login')
def buyer_requests(request):
    """View all requests made by buyer"""
    try:
        profile = request.user.profile
        if profile.role != 'buyer':
            messages.error(request, "Only buyers can view their requests.")
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('login')
    
    requests = Request.objects.filter(buyer=request.user).order_by('-created_at')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        requests = requests.filter(status=status_filter)
    
    statuses = Request.STATUS_CHOICES
    
    return render(request, 'buyer/my_requests.html', {
        'requests': requests,
        'statuses': statuses,
        'selected_status': status_filter,
        'page_title': 'My Requests'
    })
