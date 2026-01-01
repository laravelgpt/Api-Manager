from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

class SubscriptionPlan(models.Model):
    """Model representing a subscription plan with different features and pricing"""
    PLAN_TYPE_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    api_call_limit = models.IntegerField(default=1000)  # Monthly API call limit
    storage_limit = models.BigIntegerField(default=1073741824)  # Storage limit in bytes (default 1GB)
    team_size_limit = models.IntegerField(default=1)  # Max team members
    features = models.JSONField(default=list)  # List of features included in the plan
    is_active = models.BooleanField(default=True)
    is_free_trial = models.BooleanField(default=False)  # Indicates if this is a free trial plan
    trial_duration_days = models.IntegerField(default=0, help_text="Duration in days for trial plans")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.plan_type}) - ${self.price}"


class UserSubscription(models.Model):
    """Model representing a user's subscription"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('trial', 'Trial'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()
    is_recurring = models.BooleanField(default=True)  # Whether subscription auto-renews
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)  # Stripe subscription ID
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.plan.name} ({self.status})"

    def is_active_subscription(self):
        """Check if the subscription is currently active"""
        return (self.status == 'active' or self.status == 'trial') and self.end_date > timezone.now()

    def days_remaining(self):
        """Calculate days remaining in subscription"""
        if self.end_date > timezone.now():
            return (self.end_date - timezone.now()).days
        return 0

    def save(self, *args, **kwargs):
        """Override save to handle trial periods"""
        if self.plan.is_free_trial:
            self.status = 'trial'
        elif self.status == 'trial' and self.end_date < timezone.now():
            self.status = 'expired'
        super().save(*args, **kwargs)


class SubscriptionPayment(models.Model):
    """Model representing a payment for a subscription"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_payments')
    subscription = models.ForeignKey(UserSubscription, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, default='card')  # card, paypal, crypto, etc.
    transaction_id = models.CharField(max_length=255, unique=True)  # Gateway transaction ID
    invoice_number = models.CharField(max_length=100, unique=True, blank=True, null=True)
    billing_period_start = models.DateTimeField()
    billing_period_end = models.DateTimeField()
    gateway_response = models.JSONField(blank=True, null=True)  # Store gateway response
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - ${self.amount} - {self.status}"


class UserUsage(models.Model):
    """Model to track user's API usage against their subscription limits"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='usage')
    api_calls_made = models.IntegerField(default=0)
    api_calls_reset_date = models.DateTimeField(default=timezone.now)  # When the limit resets
    storage_used = models.BigIntegerField(default=0)  # Storage used in bytes
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} usage"

    def reset_usage_if_needed(self):
        """Reset usage if the reset period has passed"""
        if self.api_calls_reset_date < timezone.now() - timedelta(days=30):
            self.api_calls_made = 0
            self.api_calls_reset_date = timezone.now()
            self.save()

    def can_make_api_call(self):
        """Check if user can make another API call based on their plan"""
        try:
            subscription = self.user.subscription
            if subscription.is_active_subscription():
                return self.api_calls_made < subscription.plan.api_call_limit
        except UserSubscription.DoesNotExist:
            # If no subscription, assume basic limits
            return self.api_calls_made < 100  # Default limit for users without subscription
        return False

    def increment_api_call(self):
        """Increment API call count"""
        self.reset_usage_if_needed()
        self.api_calls_made += 1
        self.save()


class Invoice(models.Model):
    """Model for storing invoices for subscription payments"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='invoices')
    subscription_payment = models.OneToOneField(SubscriptionPayment, on_delete=models.CASCADE, related_name='invoice')
    invoice_number = models.CharField(max_length=100, unique=True)
    issue_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    items = models.JSONField()  # Details of what's being invoiced
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    pdf_url = models.URLField(blank=True, null=True)  # URL to download invoice PDF
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.user.username}"


class Refund(models.Model):
    """Model for handling refund requests and processing"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('processed', 'Processed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='refunds')
    subscription_payment = models.ForeignKey(SubscriptionPayment, on_delete=models.CASCADE, related_name='refunds')
    reason = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_refunds')
    processed_at = models.DateTimeField(null=True, blank=True)
    gateway_response = models.JSONField(blank=True, null=True)  # Store gateway response for refund
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Refund for {self.user.username} - ${self.amount} - {self.status}"


class UserActivity(models.Model):
    """Model to track user activity and engagement"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=100)  # e.g., 'api_call', 'login', 'subscription_upgrade'
    description = models.TextField()
    metadata = models.JSONField(blank=True, null=True)  # Additional data about the activity
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.activity_type} - {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']