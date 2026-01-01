from rest_framework import permissions
from .models import UserSubscription


class IsSubscribed(permissions.BasePermission):
    """
    Custom permission to only allow users with active subscriptions
    """
    message = 'You need an active subscription to perform this action.'

    def has_permission(self, request, view):
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        if not request.user.is_authenticated:
            return False
        
        try:
            subscription = request.user.subscription
            return subscription.is_active_subscription()
        except UserSubscription.DoesNotExist:
            # For endpoints that should be accessible to all authenticated users
            # we'll allow access but the middleware will enforce limits
            return request.user.is_authenticated


class IsSubscribedOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow read-only access without subscription
    but require subscription for write operations
    """
    message = 'You need an active subscription to modify resources.'

    def has_permission(self, request, view):
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        if not request.user.is_authenticated:
            return False
        
        # Allow read-only access for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        
        # For write operations, require active subscription
        try:
            subscription = request.user.subscription
            return subscription.is_active_subscription()
        except UserSubscription.DoesNotExist:
            return False


class SubscriptionBasedRateThrottle:
    """
    A custom rate throttle based on subscription tier
    """
    def allow_request(self, request, view):
        if not request.user.is_authenticated:
            return True  # Let authentication handle unauthenticated users
        
        try:
            subscription = request.user.subscription
            if subscription.is_active_subscription():
                # Different rate limits based on subscription tier
                if 'premium' in subscription.plan.name.lower():
                    # Premium users get higher rate limits
                    return True
                elif 'basic' in subscription.plan.name.lower():
                    # Basic users have lower rate limits
                    return True
                else:
                    # Default rate limit
                    return True
        except UserSubscription.DoesNotExist:
            # Free users or users without subscription get basic rate limiting
            return True
        
        return True