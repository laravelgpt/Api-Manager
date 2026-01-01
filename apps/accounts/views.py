from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
from .models import (
    SubscriptionPlan, UserSubscription, SubscriptionPayment, 
    UserUsage, Invoice, Refund, UserActivity
)
from .serializers import (
    SubscriptionPlanSerializer, UserSubscriptionSerializer, 
    SubscriptionPaymentSerializer, UserUsageSerializer, 
    InvoiceSerializer, RefundSerializer, UserActivitySerializer,
    UserSerializer
)


class SubscriptionPlanViewSet(ModelViewSet):
    queryset = SubscriptionPlan.objects.all()
    serializer_class = SubscriptionPlanSerializer

    def get_queryset(self):
        # Only return active plans by default
        queryset = SubscriptionPlan.objects.filter(is_active=True)
        # Include trial plans if requested
        include_trials = self.request.query_params.get('include_trials', 'false').lower() == 'true'
        if not include_trials:
            queryset = queryset.filter(is_free_trial=False)
        return queryset.order_by('price')


class UserSubscriptionViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSubscriptionSerializer
    queryset = UserSubscription.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return UserSubscription.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current user's subscription"""
        try:
            subscription = request.user.subscription
            serializer = self.get_serializer(subscription)
            return Response(serializer.data)
        except UserSubscription.DoesNotExist:
            return Response({'detail': 'No subscription found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'])
    def subscribe(self, request):
        """Subscribe to a plan"""
        plan_id = request.data.get('plan_id')
        plan = get_object_or_404(SubscriptionPlan, id=plan_id)

        # Check if user already has an active subscription
        try:
            current_subscription = request.user.subscription
            if current_subscription.is_active_subscription():
                return Response(
                    {'error': 'You already have an active subscription'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        except UserSubscription.DoesNotExist:
            pass  # User doesn't have a subscription yet

        # Create the subscription
        start_date = timezone.now()
        if plan.is_free_trial:
            end_date = start_date + timedelta(days=plan.trial_duration_days)
        else:
            # For paid plans, calculate end date based on plan type
            if plan.plan_type == 'monthly':
                end_date = start_date + timedelta(days=30)
            else:  # yearly
                end_date = start_date + timedelta(days=365)

        subscription = UserSubscription.objects.create(
            user=request.user,
            plan=plan,
            status='active' if not plan.is_free_trial else 'trial',
            start_date=start_date,
            end_date=end_date
        )

        # Create user usage record if it doesn't exist
        UserUsage.objects.get_or_create(user=request.user)

        serializer = self.get_serializer(subscription)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def cancel(self, request):
        """Cancel current subscription"""
        try:
            subscription = request.user.subscription
            subscription.status = 'cancelled'
            subscription.save()
            
            serializer = self.get_serializer(subscription)
            return Response(serializer.data)
        except UserSubscription.DoesNotExist:
            return Response(
                {'error': 'No subscription found'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class SubscriptionPaymentViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = SubscriptionPaymentSerializer
    queryset = SubscriptionPayment.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return SubscriptionPayment.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's payment history"""
        payments = self.get_queryset().order_by('-created_at')
        serializer = self.get_serializer(payments, many=True)
        return Response({'payments': serializer.data})


class UserUsageViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UserUsageSerializer
    queryset = UserUsage.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return UserUsage.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current user's usage"""
        usage, created = UserUsage.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(usage)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def increment_api_call(self, request):
        """Increment API call count for the user"""
        usage, created = UserUsage.objects.get_or_create(user=request.user)
        
        # Check if user can make another API call
        if not usage.can_make_api_call():
            return Response(
                {'error': 'API call limit exceeded'}, 
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        usage.increment_api_call()
        serializer = self.get_serializer(usage)
        return Response(serializer.data)


class InvoiceViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer
    queryset = Invoice.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download invoice as PDF"""
        invoice = self.get_object()
        if invoice.pdf_url:
            return Response({'pdf_url': invoice.pdf_url})
        else:
            return Response(
                {'error': 'Invoice PDF not available'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class RefundViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = RefundSerializer
    queryset = Refund.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return Refund.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def request_refund(self, request):
        """Request a refund for a payment"""
        payment_id = request.data.get('payment_id')
        reason = request.data.get('reason')

        if not payment_id or not reason:
            return Response(
                {'error': 'Payment ID and reason are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            payment = SubscriptionPayment.objects.get(
                id=payment_id, 
                user=request.user,
                status='completed'
            )
        except SubscriptionPayment.DoesNotExist:
            return Response(
                {'error': 'Payment not found or not eligible for refund'}, 
                status=status.HTTP_404_NOT_FOUND
            )

        # Check if a refund request already exists for this payment
        if Refund.objects.filter(subscription_payment=payment).exists():
            return Response(
                {'error': 'Refund already requested for this payment'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        refund = Refund.objects.create(
            user=request.user,
            subscription_payment=payment,
            reason=reason,
            amount=payment.amount,
            status='pending'
        )

        serializer = self.get_serializer(refund)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UserActivityViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UserActivitySerializer
    queryset = UserActivity.objects.none()  # Required by router, overridden by get_queryset

    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def log_activity(self, request):
        """Log a user activity"""
        activity_type = request.data.get('activity_type')
        description = request.data.get('description', '')
        metadata = request.data.get('metadata', {})

        if not activity_type:
            return Response(
                {'error': 'Activity type is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        activity = UserActivity.objects.create(
            user=request.user,
            activity_type=activity_type,
            description=description,
            metadata=metadata
        )

        serializer = self.get_serializer(activity)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CurrentUserView(APIView):
    """Get current user details with subscription info"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_serializer = UserSerializer(request.user)
        
        # Get subscription info if exists
        try:
            subscription = request.user.subscription
            subscription_serializer = UserSubscriptionSerializer(subscription)
            subscription_data = subscription_serializer.data
        except UserSubscription.DoesNotExist:
            subscription_data = None

        # Get usage info if exists
        try:
            usage = request.user.usage
            usage_serializer = UserUsageSerializer(usage)
            usage_data = usage_serializer.data
        except UserUsage.DoesNotExist:
            usage_data = None

        return Response({
            'user': user_serializer.data,
            'subscription': subscription_data,
            'usage': usage_data
        })