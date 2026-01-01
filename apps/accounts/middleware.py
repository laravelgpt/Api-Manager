from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from django.urls import resolve
from django.contrib.auth.models import User
from .models import UserSubscription, UserUsage


class SubscriptionMiddleware(MiddlewareMixin):
    """
    Middleware to enforce subscription-based access control
    """
    def process_request(self, request):
        # Skip for admin, static files, and authentication endpoints
        if (request.path.startswith('/admin/') or 
            request.path.startswith('/static/') or 
            request.path.startswith('/media/') or
            '/token/' in request.path or
            request.path == '/api/accounts/current-user/'):
            return None
        
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return None  # Let the view handle authentication
        
        # For API endpoints that require subscription validation
        if request.path.startswith('/api/'):
            try:
                user_subscription = request.user.subscription
                if not user_subscription.is_active_subscription():
                    # Check if it's a trial that expired
                    if user_subscription.status == 'expired':
                        return JsonResponse({
                            'error': 'Your trial period has expired. Please subscribe to continue using the service.'
                        }, status=402)  # 402 Payment Required
                    elif user_subscription.status == 'cancelled':
                        return JsonResponse({
                            'error': 'Your subscription has been cancelled. Please subscribe again to continue using the service.'
                        }, status=402)
            except UserSubscription.DoesNotExist:
                # User doesn't have a subscription - check if it's a free endpoint
                # For this implementation, we'll allow basic access but limit features
                pass
            
            # Check API call limits for endpoints that count as API calls
            if self.is_api_call_endpoint(request):
                try:
                    usage = request.user.usage
                    if not usage.can_make_api_call():
                        return JsonResponse({
                            'error': 'API call limit exceeded. Please upgrade your subscription or wait for the limit to reset.'
                        }, status=429)  # 429 Too Many Requests
                    
                    # Increment the API call count
                    usage.increment_api_call()
                except UserUsage.DoesNotExist:
                    # Create usage record if it doesn't exist
                    usage = UserUsage.objects.create(user=request.user)
                    usage.increment_api_call()
        
        return None
    
    def is_api_call_endpoint(self, request):
        """
        Determine if the current endpoint should count towards API usage
        """
        # Define which endpoints should count towards API usage
        api_call_endpoints = [
            'api-tester',  # Adjust based on your actual endpoint names
            'apis-list',
            'apis-detail',
            'apis-create',
            'apis-update',
            'apis-delete',
            'test-suite-run',
            'monitor-run',
            # Add more endpoints as needed
        ]
        
        # Check if the current URL name is in the list of API call endpoints
        try:
            resolver_match = resolve(request.path_info)
            if resolver_match.url_name in api_call_endpoints:
                return True
        except:
            pass
        
        # Also check for specific API patterns in the path
        api_path_patterns = [
            '/api/apis/',
            '/api/test/',
            '/api/monitor/',
            '/api/discovery/',
        ]
        
        for pattern in api_path_patterns:
            if pattern in request.path and request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
                return True
        
        return False


class UsageTrackingMiddleware(MiddlewareMixin):
    """
    Middleware to track user usage and reset limits periodically
    """
    def process_request(self, request):
        if request.user.is_authenticated:
            try:
                usage = request.user.usage
                usage.reset_usage_if_needed()
            except UserUsage.DoesNotExist:
                # Create usage record if it doesn't exist
                UserUsage.objects.create(user=request.user)
        
        return None


class SubscriptionMiddleware(MiddlewareMixin):
    """
    Middleware to enforce subscription-based access control
    """
    def process_request(self, request):
        # Skip for admin, static files, and authentication endpoints
        if (request.path.startswith('/admin/') or 
            request.path.startswith('/static/') or 
            request.path.startswith('/media/') or
            '/token/' in request.path or
            request.path == '/api/accounts/current-user/'):
            return None
        
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return None  # Let the view handle authentication
        
        # For API endpoints that require subscription validation
        if request.path.startswith('/api/'):
            try:
                user_subscription = request.user.subscription
                if not user_subscription.is_active_subscription():
                    # Check if it's a trial that expired
                    if user_subscription.status == 'expired':
                        return JsonResponse({
                            'error': 'Your trial period has expired. Please subscribe to continue using the service.'
                        }, status=402)  # 402 Payment Required
                    elif user_subscription.status == 'cancelled':
                        return JsonResponse({
                            'error': 'Your subscription has been cancelled. Please subscribe again to continue using the service.'
                        }, status=402)
            except UserSubscription.DoesNotExist:
                # User doesn't have a subscription - check if it's a free endpoint
                # For this implementation, we'll allow basic access but limit features
                pass
            
            # Check API call limits for endpoints that count as API calls
            if self.is_api_call_endpoint(request):
                try:
                    usage = request.user.usage
                    if not usage.can_make_api_call():
                        return JsonResponse({
                            'error': 'API call limit exceeded. Please upgrade your subscription or wait for the limit to reset.'
                        }, status=429)  # 429 Too Many Requests
                    
                    # Increment the API call count
                    usage.increment_api_call()
                except UserUsage.DoesNotExist:
                    # Create usage record if it doesn't exist
                    usage = UserUsage.objects.create(user=request.user)
                    usage.increment_api_call()
        
        return None
    
    def is_api_call_endpoint(self, request):
        """
        Determine if the current endpoint should count towards API usage
        """
        # Define which endpoints should count towards API usage
        api_call_endpoints = [
            'api-tester',  # Adjust based on your actual endpoint names
            'apis-list',
            'apis-detail',
            'apis-create',
            'apis-update',
            'apis-delete',
            'test-suite-run',
            'monitor-run',
            # Add more endpoints as needed
        ]
        
        # Check if the current URL name is in the list of API call endpoints
        try:
            resolver_match = resolve(request.path_info)
            if resolver_match.url_name in api_call_endpoints:
                return True
        except:
            pass
        
        # Also check for specific API patterns in the path
        api_path_patterns = [
            '/api/apis/',
            '/api/test/',
            '/api/monitor/',
            '/api/discovery/',
        ]
        
        for pattern in api_path_patterns:
            if pattern in request.path and request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
                return True
        
        return False


class UsageTrackingMiddleware(MiddlewareMixin):
    """
    Middleware to track user usage and reset limits periodically
    """
    def process_request(self, request):
        if request.user.is_authenticated:
            try:
                usage = request.user.usage
                usage.reset_usage_if_needed()
            except UserUsage.DoesNotExist:
                # Create usage record if it doesn't exist
                UserUsage.objects.create(user=request.user)
        
        return None