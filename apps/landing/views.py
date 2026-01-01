from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import LandingPage

def landing_page(request):
    """
    Main landing page view with role-based content
    """
    # Check if user is authenticated and their role
    is_admin = request.user.is_authenticated and request.user.is_staff
    is_authenticated = request.user.is_authenticated
    
    context = {
        'is_admin': is_admin,
        'is_authenticated': is_authenticated,
        'page_title': 'API Manager - Modern API Platform',
    }
    
    return render(request, 'landing/landing_page.html', context)

def admin_dashboard(request):
    """
    Admin-specific dashboard view
    """
    if not request.user.is_authenticated or not request.user.is_staff:
        # Redirect to landing page if not admin
        return landing_page(request)
    
    context = {
        'is_admin': True,
        'page_title': 'Admin Dashboard - API Manager',
    }
    
    return render(request, 'landing/admin_dashboard.html', context)

def user_dashboard(request):
    """
    User-specific dashboard view
    """
    if not request.user.is_authenticated or request.user.is_staff:
        # Redirect to landing page if not authenticated user
        return landing_page(request)
    
    context = {
        'is_authenticated': True,
        'page_title': 'User Dashboard - API Manager',
    }
    
    return render(request, 'landing/user_dashboard.html', context)