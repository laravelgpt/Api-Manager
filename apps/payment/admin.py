from django.contrib import admin
from .models import PaymentGateway, Payment, PaymentLog


@admin.register(PaymentGateway)
class PaymentGatewayAdmin(admin.ModelAdmin):
    list_display = ['name', 'provider', 'test_mode', 'is_active', 'created_at']
    list_filter = ['provider', 'test_mode', 'is_active', 'created_at']
    search_fields = ['name', 'provider']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'amount', 'currency', 'status', 'customer_email', 'created_at']
    list_filter = ['status', 'transaction_type', 'currency', 'created_at']
    search_fields = ['transaction_id', 'customer_email', 'customer_name']
    readonly_fields = ['transaction_id', 'created_at', 'updated_at']


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ['payment', 'request_method', 'status', 'is_success', 'created_at']
    list_filter = ['is_success', 'status', 'request_method', 'created_at']
    search_fields = ['payment__transaction_id', 'request_url']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('payment')