from rest_framework.routers import DefaultRouter
from .views import PaymentGatewayViewSet, PaymentViewSet, PaymentLogViewSet, CryptoPaymentGatewayViewSet, CryptoWalletViewSet, CryptoPaymentViewSet, CryptoPaymentLogViewSet

router = DefaultRouter()
router.register('gateways', PaymentGatewayViewSet)
router.register('payments', PaymentViewSet)
router.register('logs', PaymentLogViewSet)
router.register('crypto-gateways', CryptoPaymentGatewayViewSet)
router.register('crypto-wallets', CryptoWalletViewSet)
router.register('crypto-payments', CryptoPaymentViewSet)
router.register('crypto-logs', CryptoPaymentLogViewSet)

urlpatterns = router.urls