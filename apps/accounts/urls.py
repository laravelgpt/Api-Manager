from rest_framework.routers import DefaultRouter
from .views import (
    SubscriptionPlanViewSet, UserSubscriptionViewSet, 
    SubscriptionPaymentViewSet, UserUsageViewSet, 
    InvoiceViewSet, RefundViewSet, UserActivityViewSet,
    CurrentUserView
)
from django.urls import path

router = DefaultRouter()
router.register('subscription-plans', SubscriptionPlanViewSet)
router.register('user-subscriptions', UserSubscriptionViewSet)
router.register('subscription-payments', SubscriptionPaymentViewSet)
router.register('user-usage', UserUsageViewSet)
router.register('invoices', InvoiceViewSet)
router.register('refunds', RefundViewSet)
router.register('user-activities', UserActivityViewSet)

urlpatterns = [
    path('current-user/', CurrentUserView.as_view(), name='current-user'),
] + router.urls