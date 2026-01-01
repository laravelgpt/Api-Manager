from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.payment.models import CryptoPaymentGateway, CryptoWallet, CryptoPayment
from decimal import Decimal
import uuid


class Command(BaseCommand):
    help = 'Load demo data for cryptocurrency payment system'

    def handle(self, *args, **options):
        self.stdout.write('Loading cryptocurrency payment demo data...')
        
        # Create demo cryptocurrency payment gateways
        binance_gateway, created = CryptoPaymentGateway.objects.get_or_create(
            name='Binance Pay Demo',
            provider='Binance',
            api_key='demo_binance_api_key',
            secret_key='demo_binance_secret_key',
            test_mode=True,
            is_active=True,
            supported_cryptos=['BTC', 'ETH', 'BNB', 'USDT', 'USDC']
        )
        if created:
            self.stdout.write(f'Created {binance_gateway.name}')

        coinbase_gateway, created = CryptoPaymentGateway.objects.get_or_create(
            name='Coinbase Commerce Demo',
            provider='Coinbase',
            api_key='demo_coinbase_api_key',
            secret_key='demo_coinbase_secret_key',
            test_mode=True,
            is_active=True,
            supported_cryptos=['BTC', 'ETH', 'LTC', 'BCH', 'USDC', 'Dai']
        )
        if created:
            self.stdout.write(f'Created {coinbase_gateway.name}')

        # Get or create a demo user
        demo_user, created = User.objects.get_or_create(
            username='crypto_demo_user',
            defaults={
                'email': 'crypto@example.com',
                'first_name': 'Crypto',
                'last_name': 'Demo User'
            }
        )
        if created:
            demo_user.set_password('demopass123')
            demo_user.save()
            self.stdout.write('Created demo user')

        # Create demo crypto wallets
        btc_wallet, created = CryptoWallet.objects.get_or_create(
            user=demo_user,
            gateway=binance_gateway,
            crypto_type='BTC',
            wallet_address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',  # Example BTC address
            defaults={
                'balance': Decimal('0.50000000'),
                'is_active': True
            }
        )
        if created:
            self.stdout.write('Created BTC wallet')

        eth_wallet, created = CryptoWallet.objects.get_or_create(
            user=demo_user,
            gateway=binance_gateway,
            crypto_type='ETH',
            wallet_address='0x742d35Cc6634C0532925a3b844Bc454e4438f44e',  # Example ETH address
            defaults={
                'balance': Decimal('2.50000000'),
                'is_active': True
            }
        )
        if created:
            self.stdout.write('Created ETH wallet')

        # Create demo crypto payments
        crypto_payment_1, created = CryptoPayment.objects.get_or_create(
            gateway=binance_gateway,
            transaction_id=f"crypto_{uuid.uuid4().hex[:16]}",
            crypto_type='BTC',
            amount=Decimal('0.01000000'),
            amount_usd=Decimal('600.00'),
            from_address='1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',
            to_address='1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2',
            description='Demo Bitcoin payment',
            status='completed',
            defaults={
                'user': demo_user,
                'blockchain_transaction_id': f"btc_tx_{uuid.uuid4().hex[:16]}"
            }
        )
        if created:
            self.stdout.write('Created demo BTC payment 1')

        crypto_payment_2, created = CryptoPayment.objects.get_or_create(
            gateway=coinbase_gateway,
            transaction_id=f"crypto_{uuid.uuid4().hex[:16]}",
            crypto_type='ETH',
            amount=Decimal('0.10000000'),
            amount_usd=Decimal('300.00'),
            from_address='0x742d35Cc6634C0532925a3b844Bc454e4438f44e',
            to_address='0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B',
            description='Demo Ethereum payment',
            status='pending',
            defaults={
                'user': demo_user
            }
        )
        if created:
            self.stdout.write('Created demo ETH payment 1')

        crypto_payment_3, created = CryptoPayment.objects.get_or_create(
            gateway=binance_gateway,
            transaction_id=f"crypto_{uuid.uuid4().hex[:16]}",
            crypto_type='BNB',
            amount=Decimal('2.50000000'),
            amount_usd=Decimal('750.00'),
            from_address='bnb1kd65etd5z5433kfjx0pfy58l609jn6c6yte59',  # Example BNB address
            to_address='bnb1u2feta0pu24st29g253sr89ny55hr663nkl03l',  # Example BNB address
            description='Demo Binance Coin payment',
            status='confirmed',
            defaults={
                'user': demo_user,
                'blockchain_transaction_id': f"bnb_tx_{uuid.uuid4().hex[:16]}"
            }
        )
        if created:
            self.stdout.write('Created demo BNB payment 1')

        self.stdout.write(
            self.style.SUCCESS(
                'Successfully loaded cryptocurrency payment demo data'
            )
        )