from django.shortcuts import render
from django.http import JsonResponse
from apps.apis.models import Api
from apps.logs.models import ApiLog
from apps.apis.services import test_api
from apps.apis.views import ApiViewSet
from apps.discovery.models import DiscoveredEndpoint, EndpointDiscoveryLog, APIKeyValidationLog
import json


def dashboard(request):
    apis = Api.objects.all()
    logs = ApiLog.objects.select_related('api').all()[:10]  # Get last 10 logs with API info
    
    # Get statistics for dashboard
    from django.contrib.auth.models import User
    from apps.accounts.models import UserSubscription, SubscriptionPayment
    from django.db.models import Sum

    total_users = User.objects.count()
    total_api_logs = ApiLog.objects.count()
    active_subs = UserSubscription.objects.filter(status='active').count()
    
    # Calculate Revenue
    revenue_data = SubscriptionPayment.objects.filter(status='completed').aggregate(Sum('amount'))
    total_revenue = revenue_data['amount__sum'] or 0

    # Fetch Latest Logs
    latest_logs = ApiLog.objects.order_by('-created_at')[:6]
    
    # Fetch Latest Errors
    latest_errors = ApiLog.objects.filter(is_success=False).order_by('-created_at')[:5]
    
    # Calculate Statistics
    from django.db.models import Avg, Count
    
    total_logs_count = ApiLog.objects.count()
    success_count = ApiLog.objects.filter(is_success=True).count()
    success_rate = (success_count / total_logs_count * 100) if total_logs_count > 0 else 100
    
    avg_time = ApiLog.objects.aggregate(Avg('execution_time'))['execution_time__avg'] or 0
    
    # Chart Data (Last 7 Days)
    from django.utils import timezone
    from datetime import timedelta
    
    today = timezone.now().date()
    dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
    chart_labels = [date.strftime("%b %d") for date in dates]
    chart_data = []
    
    for date in dates:
        count = ApiLog.objects.filter(created_at__date=date).count()
        chart_data.append(count)

    # Heuristic for progress bar: 2s = 100%
    avg_time_percent = min((avg_time / 2.0) * 100, 100) if avg_time else 0

    context = {
        'segment': 'dashboard',
        'apis': apis,
        'logs': latest_logs, # Use latest_logs for the table
        'errors': latest_errors,
        'total_users': total_users,
        'total_api_logs': total_api_logs,
        'active_subs': active_subs,
        'total_revenue': total_revenue,
        'success_rate': round(success_rate, 1),
        'avg_execution_time': round(avg_time, 3),
        'avg_time_percent': int(avg_time_percent),
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }
    
    # Use the improved admin_soft template
    return render(request, 'pages/index.html', context)


def api_test_view(request, api_id):
    if request.method == 'POST':
        try:
            api = Api.objects.get(id=api_id)
            result = test_api(api)
            return JsonResponse(result)
        except Api.DoesNotExist:
            return JsonResponse({'error': 'API not found'}, status=404)
    return JsonResponse({'error': 'Invalid request method'}, status=400)


def api_test_history(request):
    """View to show API test history"""
    logs = ApiLog.objects.select_related('api').order_by('-created_at')[:50]
    
    return render(request, 'dashboard/test_history.html', {
        'logs': logs
    })


def api_tester_interface(request):
    """View for the API testing interface"""
    apis = Api.objects.all()
    
    return render(request, 'dashboard/api_tester.html', {
        'apis': apis
    })


def visualize_api_response(request):
    """View to visualize API response in table format"""
    import json
    
    # This would normally receive response data from a test
    # For demo purposes, we'll create sample data
    sample_response = [
        {"id": 1, "name": "John Doe", "email": "john@example.com", "status": "active"},
        {"id": 2, "name": "Jane Smith", "email": "jane@example.com", "status": "inactive"},
        {"id": 3, "name": "Bob Johnson", "email": "bob@example.com", "status": "active"}
    ]
    
    # Detect schema from response
    if sample_response and isinstance(sample_response, list) and len(sample_response) > 0:
        schema = list(sample_response[0].keys())  # Get keys from first item as schema
    else:
        schema = []
    
    context = {
        'schema': schema,
        'data': sample_response,
        'response_json': json.dumps(sample_response, indent=2)
    }
    
    return render(request, 'dashboard/response_visualizer.html', context)


def payment_dashboard(request):
    """View for payment dashboard"""
    from apps.payment.models import PaymentGateway, Payment, CryptoPaymentGateway, CryptoPayment
    
    gateways = PaymentGateway.objects.all()
    crypto_gateways = CryptoPaymentGateway.objects.all()
    payments = Payment.objects.all().order_by('-created_at')[:10]  # Last 10 traditional payments
    crypto_payments = CryptoPayment.objects.all().order_by('-created_at')[:10]  # Last 10 crypto payments
    
    # Traditional payment statistics
    total_payments = Payment.objects.count()
    successful_payments = Payment.objects.filter(status='completed').count()
    failed_payments = Payment.objects.filter(status='failed').count()
    total_revenue = sum([float(p.amount) for p in Payment.objects.filter(status='completed')])
    
    # Cryptocurrency payment statistics
    total_crypto_payments = CryptoPayment.objects.count()
    successful_crypto_payments = CryptoPayment.objects.filter(status='completed').count()
    failed_crypto_payments = CryptoPayment.objects.filter(status='failed').count()
    pending_crypto_payments = CryptoPayment.objects.filter(status='pending').count()
    
    context = {
        'gateways': gateways,
        'crypto_gateways': crypto_gateways,
        'payments': list(payments) + list(crypto_payments),  # Combine both types
        'total_payments': total_payments,
        'successful_payments': successful_payments,
        'failed_payments': failed_payments,
        'total_revenue': total_revenue,
        'total_crypto_payments': total_crypto_payments,
        'successful_crypto_payments': successful_crypto_payments,
        'failed_crypto_payments': failed_crypto_payments,
        'pending_crypto_payments': pending_crypto_payments,
    }
    
    return render(request, 'dashboard/payment_dashboard.html', context)


def discovery_interface(request):
    """View for discovery interface"""
    return render(request, 'dashboard/discovery_interface.html')


def discovered_endpoints(request):
    """View for discovered endpoints management"""
    endpoints = DiscoveredEndpoint.objects.all().order_by('-discovered_at')[:50]
    
    context = {
        'endpoints': endpoints,
    }
    
    return render(request, 'dashboard/discovered_endpoints.html', context)


def validation_interface(request):
    """View for API key validation interface"""
    endpoints = DiscoveredEndpoint.objects.all().order_by('-discovered_at')[:20]
    
    context = {
        'endpoints': endpoints,
    }
    
    return render(request, 'dashboard/validation_interface.html', context)


def discovery_history(request):
    """View for discovery history dashboard"""
    discovery_logs = EndpointDiscoveryLog.objects.all().order_by('-created_at')[:20]
    validation_logs = APIKeyValidationLog.objects.all().order_by('-created_at')[:20]
    
    # Statistics
    total_discoveries = EndpointDiscoveryLog.objects.count()
    successful_discoveries = EndpointDiscoveryLog.objects.filter(
        status=EndpointDiscoveryLog.STATUS_SUCCESS
    ).count()
    total_endpoints = DiscoveredEndpoint.objects.count()
    total_validations = APIKeyValidationLog.objects.count()
    
    context = {
        'discovery_logs': discovery_logs,
        'validation_logs': validation_logs,
        'total_discoveries': total_discoveries,
        'successful_discoveries': successful_discoveries,
        'total_endpoints': total_endpoints,
        'total_validations': total_validations,
    }
    
    return render(request, 'dashboard/discovery_history.html', context)