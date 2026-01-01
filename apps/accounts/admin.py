from django.contrib import admin
from .models import (
    SubscriptionPlan, UserSubscription, SubscriptionPayment, 
    UserUsage, Invoice, Refund, UserActivity
)

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'plan_type', 'price', 'currency', 'is_active')
    list_filter = ('plan_type', 'is_active', 'is_free_trial')
    search_fields = ('name', 'description')

@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'start_date', 'end_date', 'is_recurring')
    list_filter = ('status', 'is_recurring', 'plan')
    search_fields = ('user__username', 'stripe_subscription_id')

@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'currency', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'currency')
    search_fields = ('user__username', 'transaction_id', 'invoice_number')

@admin.register(UserUsage)
class UserUsageAdmin(admin.ModelAdmin):
    list_display = ('user', 'api_calls_made', 'api_calls_reset_date', 'last_updated')
    search_fields = ('user__username',)

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'user', 'amount', 'currency', 'status', 'due_date')
    list_filter = ('status', 'currency')
    search_fields = ('invoice_number', 'user__username')

@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'status', 'processed_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'reason')

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'description', 'timestamp')
    list_filter = ('activity_type',)
    search_fields = ('user__username', 'description')
