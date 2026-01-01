from .models import CryptoPaymentGateway, CryptoPayment, CryptoPaymentLog
from decimal import Decimal
import uuid
import time
import json


class CryptoPaymentService:
    """Service class for handling cryptocurrency payment operations"""
    
    @staticmethod
    def create_crypto_payment(gateway_id, crypto_type, amount, to_address, customer_email, customer_name, 
                             user_id=None, description='', metadata=None):
        """Create a new cryptocurrency payment"""
        try:
            gateway = CryptoPaymentGateway.objects.get(id=gateway_id)
        except CryptoPaymentGateway.DoesNotExist:
            raise ValueError("Crypto payment gateway not found")
        
        # Generate a unique transaction ID
        transaction_id = f"crypto_{uuid.uuid4().hex[:16]}"
        
        # Create crypto payment record
        crypto_payment = CryptoPayment.objects.create(
            gateway=gateway,
            transaction_id=transaction_id,
            crypto_type=crypto_type,
            amount=Decimal(str(amount)),
            to_address=to_address,
            description=description,
            customer_email=customer_email,
            customer_name=customer_name,
            metadata=metadata or {}
        )
        
        # If user is provided, associate with payment
        if user_id:
            from django.contrib.auth.models import User
            try:
                user = User.objects.get(id=user_id)
                crypto_payment.user = user
                crypto_payment.save()
            except User.DoesNotExist:
                pass  # User not required for all payments
        
        return crypto_payment
    
    @staticmethod
    def process_crypto_payment(crypto_payment, request_data):
        """Process cryptocurrency payment with mock implementation"""
        start_time = time.time()
        
        # For demo purposes, simulate different responses based on amount
        amount = float(crypto_payment.amount)
        success = True
        status_code = 200
        response_data = {}
        
        if amount <= 0:
            success = False
            status_code = 400
            response_data = {"error": "Amount must be greater than 0"}
        elif crypto_payment.customer_email == "fail@example.com":
            success = False
            status_code = 402
            response_data = {"error": "Payment failed", "code": "PAYMENT_DECLINED"}
        else:
            # Simulate successful crypto payment
            response_data = {
                "id": crypto_payment.transaction_id,
                "object": "crypto_charge",
                "amount": float(crypto_payment.amount),
                "crypto_type": crypto_payment.crypto_type,
                "to_address": crypto_payment.to_address,
                "status": "pending" if success else "failed",
                "customer": {
                    "email": crypto_payment.customer_email,
                    "name": crypto_payment.customer_name
                },
                "description": crypto_payment.description,
                "payment_request": {
                    "url": f"https://api.{crypto_payment.gateway.provider.lower()}.com/pay/{crypto_payment.transaction_id}",
                    "qr_code": f"bitcoin:{crypto_payment.to_address}?amount={crypto_payment.amount}"  # Example QR code
                },
                "created": int(time.time())
            }
        
        execution_time = time.time() - start_time
        
        # Update payment status
        if success:
            crypto_payment.status = 'pending'  # Crypto payments typically start as pending
        else:
            crypto_payment.status = 'failed'
        crypto_payment.gateway_response = response_data
        crypto_payment.save()
        
        # Create crypto payment log
        CryptoPaymentLog.objects.create(
            payment=crypto_payment,
            request_method='POST',
            request_url=f"https://api.{crypto_payment.gateway.provider.lower()}.com/payments",
            request_headers={'Content-Type': 'application/json'},
            request_body=json.dumps(request_data),
            status=status_code,
            response_headers={'Content-Type': 'application/json'},
            response_body=json.dumps(response_data),
            execution_time=execution_time,
            is_success=success
        )
        
        return {
            'payment_id': crypto_payment.transaction_id,
            'status': crypto_payment.status,
            'amount': str(crypto_payment.amount),
            'crypto_type': crypto_payment.crypto_type,
            'to_address': crypto_payment.to_address,
            'success': success,
            'response': response_data,
            'execution_time': execution_time
        }
    
    @staticmethod
    def confirm_crypto_payment(payment_id):
        """Confirm a cryptocurrency payment after blockchain confirmation"""
        try:
            crypto_payment = CryptoPayment.objects.get(id=payment_id)
        except CryptoPayment.DoesNotExist:
            raise ValueError("Crypto payment not found")
        
        # Update payment status to confirmed
        crypto_payment.status = 'confirmed'
        crypto_payment.current_confirmations = crypto_payment.confirmations_required  # Simulate full confirmations
        crypto_payment.save()
        
        # Create confirmation log
        CryptoPaymentLog.objects.create(
            payment=crypto_payment,
            request_method='POST',
            request_url=f"https://api.{crypto_payment.gateway.provider.lower()}.com/payments/{crypto_payment.transaction_id}/confirm",
            request_headers={'Content-Type': 'application/json'},
            request_body=json.dumps({'status': 'confirmed'}),
            status=200,
            response_headers={'Content-Type': 'application/json'},
            response_body=json.dumps({
                'id': crypto_payment.transaction_id,
                'status': 'confirmed',
                'confirmations': crypto_payment.confirmations_required
            }),
            is_success=True
        )
        
        return {
            'transaction_id': crypto_payment.transaction_id,
            'status': 'confirmed',
            'amount': str(crypto_payment.amount)
        }
    
    @staticmethod
    def get_supported_cryptos(gateway_id):
        """Get supported cryptocurrencies for a gateway"""
        try:
            gateway = CryptoPaymentGateway.objects.get(id=gateway_id)
            return gateway.supported_cryptos
        except CryptoPaymentGateway.DoesNotExist:
            raise ValueError("Crypto payment gateway not found")