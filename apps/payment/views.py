from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.contrib.auth.models import User
from .models import PaymentGateway, Payment, PaymentLog, CryptoPaymentGateway, CryptoWallet, CryptoPayment, CryptoPaymentLog
from .serializers import PaymentGatewaySerializer, PaymentSerializer, PaymentLogSerializer, CryptoPaymentGatewaySerializer, CryptoWalletSerializer, CryptoPaymentSerializer, CryptoPaymentLogSerializer
from .services import CryptoPaymentService
import uuid
import time
import json


class PaymentGatewayViewSet(ModelViewSet):
    queryset = PaymentGateway.objects.all()
    serializer_class = PaymentGatewaySerializer


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    @action(detail=False, methods=['post'])
    def create_payment(self, request):
        """Create a new payment transaction"""
        # Extract data from request
        gateway_id = request.data.get('gateway_id')
        amount = request.data.get('amount')
        currency = request.data.get('currency', 'USD')
        customer_email = request.data.get('customer_email')
        customer_name = request.data.get('customer_name')
        description = request.data.get('description', '')
        payment_method = request.data.get('payment_method', 'card')

        if not all([gateway_id, amount, customer_email, customer_name]):
            return Response(
                {'error': 'Missing required fields'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            gateway = PaymentGateway.objects.get(id=gateway_id)
        except PaymentGateway.DoesNotExist:
            return Response(
                {'error': 'Payment gateway not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Generate a unique transaction ID
        transaction_id = f"txn_{uuid.uuid4().hex[:16]}"

        # Create payment record
        payment = Payment.objects.create(
            gateway=gateway,
            transaction_id=transaction_id,
            amount=amount,
            currency=currency,
            description=description,
            customer_email=customer_email,
            customer_name=customer_name,
            payment_method=payment_method
        )

        # Simulate payment processing
        result = self.simulate_payment_processing(payment, request.data)

        return Response(result, status=status.HTTP_201_CREATED)

    def simulate_payment_processing(self, payment, request_data):
        """Simulate payment processing with mock responses"""
        start_time = time.time()

        # For demo purposes, simulate different responses based on amount
        amount = float(payment.amount)
        success = True
        status_code = 200
        response_data = {}

        if amount <= 0:
            success = False
            status_code = 400
            response_data = {"error": "Amount must be greater than 0"}
        elif amount > 10000:  # High amount simulation
            success = False
            status_code = 402  # Payment Required (in real world)
            response_data = {"error": "Transaction amount too high", "code": "HIGH_AMOUNT"}
        elif payment.customer_email == "fail@example.com":
            success = False
            status_code = 402
            response_data = {"error": "Payment failed", "code": "PAYMENT_DECLINED"}
        else:
            # Simulate successful payment
            response_data = {
                "id": payment.transaction_id,
                "object": "charge",
                "amount": int(float(payment.amount) * 100),  # Convert to cents
                "currency": payment.currency.lower(),
                "status": "succeeded" if success else "failed",
                "customer": {
                    "email": payment.customer_email,
                    "name": payment.customer_name
                },
                "description": payment.description,
                "payment_method_details": {
                    "type": payment.payment_method,
                    payment.payment_method: {
                        "last4": "1234",
                        "brand": "visa"
                    }
                },
                "created": int(time.time())
            }

        execution_time = time.time() - start_time

        # Update payment status
        if success:
            payment.status = 'completed'
        else:
            payment.status = 'failed'
        payment.gateway_response = response_data
        payment.save()

        # Create payment log
        PaymentLog.objects.create(
            payment=payment,
            request_method='POST',
            request_url=f"https://api.{payment.gateway.provider.lower()}.com/charges",
            request_headers={'Content-Type': 'application/json'},
            request_body=json.dumps(request_data),
            status=status_code,
            response_headers={'Content-Type': 'application/json'},
            response_body=json.dumps(response_data),
            execution_time=execution_time,
            is_success=success
        )

        return {
            'payment_id': payment.transaction_id,
            'status': payment.status,
            'amount': str(payment.amount),
            'currency': payment.currency,
            'success': success,
            'response': response_data,
            'execution_time': execution_time
        }

    @action(detail=False, methods=['post'])
    def refund_payment(self, request, pk=None):
        """Refund a payment"""
        transaction_id = request.data.get('transaction_id')

        if not transaction_id:
            return Response(
                {'error': 'Transaction ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            payment = Payment.objects.get(transaction_id=transaction_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Update payment status to refunded
        payment.status = 'refunded'
        payment.save()

        # Create a refund log
        PaymentLog.objects.create(
            payment=payment,
            request_method='POST',
            request_url=f"https://api.{payment.gateway.provider.lower()}.com/refunds",
            request_headers={'Content-Type': 'application/json'},
            request_body=json.dumps({'transaction_id': transaction_id}),
            status=200,
            response_headers={'Content-Type': 'application/json'},
            response_body=json.dumps({
                'id': f"ref_{uuid.uuid4().hex[:16]}",
                'transaction_id': transaction_id,
                'amount': str(payment.amount),
                'status': 'refunded'
            }),
            is_success=True
        )

        return Response({
            'transaction_id': transaction_id,
            'status': 'refunded',
            'amount': str(payment.amount)
        })

    @action(detail=False, methods=['get'])
    def payment_history(self, request):
        """Get payment history"""
        payments = Payment.objects.all().order_by('-created_at')
        serializer = self.get_serializer(payments, many=True)
        return Response({'payments': serializer.data})


class PaymentLogViewSet(ModelViewSet):
    queryset = PaymentLog.objects.all()
    serializer_class = PaymentLogSerializer


class CryptoPaymentGatewayViewSet(ModelViewSet):
    queryset = CryptoPaymentGateway.objects.all()
    serializer_class = CryptoPaymentGatewaySerializer


class CryptoWalletViewSet(ModelViewSet):
    queryset = CryptoWallet.objects.all()
    serializer_class = CryptoWalletSerializer


class CryptoPaymentViewSet(ModelViewSet):
    queryset = CryptoPayment.objects.all()
    serializer_class = CryptoPaymentSerializer

    @action(detail=False, methods=['post'])
    def create_crypto_payment(self, request):
        """Create a new cryptocurrency payment transaction"""
        gateway_id = request.data.get('gateway_id')
        crypto_type = request.data.get('crypto_type')
        amount = request.data.get('amount')
        to_address = request.data.get('to_address')
        user_id = request.data.get('user_id')
        customer_email = request.data.get('customer_email')
        customer_name = request.data.get('customer_name')
        description = request.data.get('description', '')
        metadata = request.data.get('metadata', {})

        if not all([gateway_id, crypto_type, amount, to_address, customer_email, customer_name]):
            return Response(
                {'error': 'Missing required fields'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            result = CryptoPaymentService.create_crypto_payment(
                gateway_id, crypto_type, amount, to_address, customer_email, customer_name,
                user_id, description, metadata
            )
            
            # Process the crypto payment
            process_result = CryptoPaymentService.process_crypto_payment(result, request.data)
            
            return Response(process_result, status=status.HTTP_201_CREATED)
        
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': 'An error occurred while creating the payment'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def confirm_crypto_payment(self, request, pk=None):
        """Confirm a cryptocurrency payment after blockchain confirmation"""
        try:
            result = CryptoPaymentService.confirm_crypto_payment(pk)
            return Response(result)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': 'An error occurred while confirming the payment'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def crypto_payment_history(self, request):
        """Get cryptocurrency payment history"""
        payments = CryptoPayment.objects.all().order_by('-created_at')
        serializer = self.get_serializer(payments, many=True)
        return Response({'payments': serializer.data})

    @action(detail=True, methods=['get'])
    def supported_cryptos(self, request, pk=None):
        """Get supported cryptocurrencies for a gateway"""
        try:
            supported_cryptos = CryptoPaymentService.get_supported_cryptos(pk)
            return Response({'supported_cryptos': supported_cryptos})
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': 'An error occurred while fetching supported cryptocurrencies'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CryptoPaymentLogViewSet(ModelViewSet):
    queryset = CryptoPaymentLog.objects.all()
    serializer_class = CryptoPaymentLogSerializer