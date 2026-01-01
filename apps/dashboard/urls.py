from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api-tester/', views.api_tester_interface, name='api_tester'),
    path('test-history/', views.api_test_history, name='test_history'),
    path('response-visualizer/', views.visualize_api_response, name='response_visualizer'),
    path('payment-dashboard/', views.payment_dashboard, name='payment_dashboard'),
    path('discovery/', views.discovery_interface, name='discovery_interface'),
    path('discovered-endpoints/', views.discovered_endpoints, name='discovered_endpoints'),
    path('validation/', views.validation_interface, name='validation_interface'),
    path('discovery-history/', views.discovery_history, name='discovery_history'),
    path('billing/', views.payment_dashboard, name='billing'),
    path('billing/history/', views.payment_dashboard, name='billing_history'),
]