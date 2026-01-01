from rest_framework import serializers
from .models import PaymentGateway, Payment, PaymentLog, CryptoPaymentGateway, CryptoWallet, CryptoPayment, CryptoPaymentLog


class PaymentGatewaySerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentGateway
        fields = '__all__'
        extra_kwargs = {
            'api_key': {'write_only': True},
            'secret_key': {'write_only': True},
        }


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


class PaymentLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentLog
        fields = '__all__'


class CryptoPaymentGatewaySerializer(serializers.ModelSerializer):
    class Meta:
        model = CryptoPaymentGateway
        fields = '__all__'
        extra_kwargs = {
            'api_key': {'write_only': True},
            'secret_key': {'write_only': True},
            'webhook_secret': {'write_only': True},
        }


class CryptoWalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = CryptoWallet
        fields = '__all__'


class CryptoPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CryptoPayment
        fields = '__all__'


class CryptoPaymentLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CryptoPaymentLog
        fields = '__all__'