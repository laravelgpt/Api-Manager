from django.core.management.base import BaseCommand
from apps.payment.models import PaymentGateway, Payment
from django.contrib.auth.models import User
import random
from decimal import Decimal


class Command(BaseCommand):
    help = 'Load demo payment data for API Manager'

    def handle(self, *args, **options):
        self.stdout.write('Loading payment demo data...')
        
        # Clear existing payment data
        Payment.objects.all().delete()
        PaymentGateway.objects.all().delete()
        
        # Create sample payment gateways
        gateways = [
            {
                'name': 'Stripe Demo Gateway',
                'provider': 'Stripe',
                'api_key': 'sk_test_demo_key_12345',
                'secret_key': 'sk_test_secret_67890',
                'test_mode': True,
                'is_active': True
            },
            {
                'name': 'PayPal Demo Gateway',
                'provider': 'PayPal',
                'api_key': 'paypal_demo_key_12345',
                'secret_key': 'paypal_secret_67890',
                'test_mode': True,
                'is_active': True
            },
            {
                'name': 'Square Demo Gateway',
                'provider': 'Square',
                'api_key': 'square_demo_key_12345',
                'secret_key': 'square_secret_67890',
                'test_mode': True,
                'is_active': True
            }
        ]
        
        created_gateways = []
        for gateway_data in gateways:
            gateway = PaymentGateway.objects.create(**gateway_data)
            created_gateways.append(gateway)
            self.stdout.write(
                self.style.SUCCESS(f'Created payment gateway: {gateway.name}')
            )
        
        # Get or create a demo user
        user, created = User.objects.get_or_create(
            username='demouser',
            defaults={
                'email': 'demo@api-manager.com',
                'first_name': 'Demo',
                'last_name': 'User'
            }
        )
        
        # Create sample payments
        sample_payments = [
            {
                'amount': Decimal('29.99'),
                'currency': 'USD',
                'description': 'Subscription payment',
                'customer_email': 'customer1@example.com',
                'customer_name': 'John Doe',
                'payment_method': 'card'
            },
            {
                'amount': Decimal('99.99'),
                'currency': 'USD',
                'description': 'Product purchase',
                'customer_email': 'customer2@example.com',
                'customer_name': 'Jane Smith',
                'payment_method': 'card'
            },
            {
                'amount': Decimal('149.50'),
                'currency': 'USD',
                'description': 'Service payment',
                'customer_email': 'customer3@example.com',
                'customer_name': 'Bob Johnson',
                'payment_method': 'paypal'
            },
            {
                'amount': Decimal('19.99'),
                'currency': 'USD',
                'description': 'Digital product',
                'customer_email': 'customer4@example.com',
                'customer_name': 'Alice Williams',
                'payment_method': 'card'
            },
            {
                'amount': Decimal('299.00'),
                'currency': 'USD',
                'description': 'Premium package',
                'customer_email': 'customer5@example.com',
                'customer_name': 'Charlie Brown',
                'payment_method': 'card'
            }
        ]
        
        for i, payment_data in enumerate(sample_payments):
            gateway = random.choice(created_gateways)
            
            payment = Payment.objects.create(
                gateway=gateway,
                user=user if i % 2 == 0 else None,  # Alternate between having user and not
                transaction_id=f"demo_txn_{i+1:03d}",
                amount=payment_data['amount'],
                currency=payment_data['currency'],
                description=payment_data['description'],
                customer_email=payment_data['customer_email'],
                customer_name=payment_data['customer_name'],
                payment_method=payment_data['payment_method'],
                status=random.choice(['completed', 'completed', 'completed', 'failed'])  # Mostly successful
            )
            
            self.stdout.write(
                self.style.SUCCESS(f'Created payment: {payment.transaction_id}')
            )
        
        self.stdout.write(
            self.style.SUCCESS('Payment demo data loaded successfully!')
        )