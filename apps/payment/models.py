from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


class PaymentGateway(models.Model):
    """Model representing a payment gateway provider"""
    name = models.CharField(max_length=100)
    provider = models.CharField(max_length=100)  # e.g., Stripe, PayPal, Square
    api_key = models.CharField(max_length=255)
    secret_key = models.CharField(max_length=255)
    test_mode = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.provider})"


class Payment(models.Model):
    """Model representing a payment transaction"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    TRANSACTION_TYPES = [
        ('charge', 'Charge'),
        ('refund', 'Refund'),
        ('capture', 'Capture'),
        ('authorize', 'Authorize'),
    ]

    gateway = models.ForeignKey(PaymentGateway, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    transaction_id = models.CharField(max_length=255, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES, default='charge')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    customer_email = models.EmailField()
    customer_name = models.CharField(max_length=255)
    payment_method = models.CharField(max_length=50, default='card')  # card, paypal, etc.
    gateway_response = models.JSONField(blank=True, null=True)  # Store gateway response
    metadata = models.JSONField(blank=True, null=True)  # Additional metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.transaction_id} - {self.amount} {self.currency} - {self.status}"


class PaymentLog(models.Model):
    """Model for logging payment gateway interactions"""
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE)
    request_method = models.CharField(max_length=10, default='POST')
    request_url = models.URLField()
    request_headers = models.JSONField(blank=True, null=True)
    request_body = models.TextField(blank=True, null=True)
    request_params = models.JSONField(blank=True, null=True)
    status = models.IntegerField()
    response_headers = models.JSONField(blank=True, null=True)
    response_body = models.TextField()
    execution_time = models.FloatField(null=True, blank=True)  # in seconds
    error_message = models.TextField(blank=True, null=True)
    is_success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status_text = "Success" if self.is_success else "Failed"
        return f"Payment {self.payment.transaction_id} - {self.request_method} - {self.status} - {status_text}"

    class Meta:
        ordering = ['-created_at']


class CryptoPaymentGateway(models.Model):
    """Model representing a cryptocurrency payment gateway provider"""
    name = models.CharField(max_length=100)
    provider = models.CharField(max_length=100)  # e.g., Binance, Coinbase, etc.
    api_key = models.CharField(max_length=255)
    secret_key = models.CharField(max_length=255)
    webhook_secret = models.CharField(max_length=255, blank=True, null=True)
    test_mode = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    supported_cryptos = models.JSONField(default=list, help_text="List of supported cryptocurrencies")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.provider})"


class CryptoWallet(models.Model):
    """Model representing a cryptocurrency wallet for a user"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    gateway = models.ForeignKey(CryptoPaymentGateway, on_delete=models.CASCADE)
    crypto_type = models.CharField(max_length=20, help_text="Cryptocurrency type e.g. BTC, ETH, BNB")
    wallet_address = models.CharField(max_length=255, unique=True)
    public_key = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    balance = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0.00000000'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.crypto_type} ({self.wallet_address[:10]}...)"


class CryptoPayment(models.Model):
    """Model representing a cryptocurrency payment transaction"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
        ('expired', 'Expired'),
    ]

    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('payment', 'Payment'),
        ('refund', 'Refund'),
    ]

    gateway = models.ForeignKey(CryptoPaymentGateway, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    transaction_id = models.CharField(max_length=255, unique=True)
    crypto_type = models.CharField(max_length=20, help_text="Cryptocurrency type e.g. BTC, ETH, BNB")
    amount = models.DecimalField(max_digits=20, decimal_places=8)  # Support for small crypto amounts
    amount_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # USD equivalent
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES, default='payment')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    from_address = models.CharField(max_length=255, blank=True)  # Sender address
    to_address = models.CharField(max_length=255)  # Receiver address
    description = models.TextField(blank=True)
    payment_request_url = models.URLField(blank=True, null=True)  # Payment request URL
    payment_qr_code = models.TextField(blank=True, null=True)  # QR code data
    blockchain_transaction_id = models.CharField(max_length=255, blank=True, null=True)  # Actual blockchain tx ID
    confirmations_required = models.IntegerField(default=6)
    current_confirmations = models.IntegerField(default=0)
    gateway_response = models.JSONField(blank=True, null=True)  # Store gateway response
    metadata = models.JSONField(blank=True, null=True)  # Additional metadata
    expires_at = models.DateTimeField(null=True, blank=True)  # When payment request expires
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.transaction_id} - {self.amount} {self.crypto_type} - {self.status}"


class CryptoPaymentLog(models.Model):
    """Model for logging cryptocurrency payment gateway interactions"""
    payment = models.ForeignKey(CryptoPayment, on_delete=models.CASCADE)
    request_method = models.CharField(max_length=10, default='POST')
    request_url = models.URLField()
    request_headers = models.JSONField(blank=True, null=True)
    request_body = models.TextField(blank=True, null=True)
    request_params = models.JSONField(blank=True, null=True)
    status = models.IntegerField()
    response_headers = models.JSONField(blank=True, null=True)
    response_body = models.TextField()
    execution_time = models.FloatField(null=True, blank=True)  # in seconds
    error_message = models.TextField(blank=True, null=True)
    is_success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status_text = "Success" if self.is_success else "Failed"
        return f"Crypto Payment {self.payment.transaction_id} - {self.request_method} - {self.status} - {status_text}"

    class Meta:
        ordering = ['-created_at']