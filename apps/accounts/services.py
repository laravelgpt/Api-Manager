from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import (
    SubscriptionPlan, UserSubscription, SubscriptionPayment, 
    UserUsage, Invoice, Refund, UserActivity
)


class SubscriptionService:
    """Service class for handling subscription-related operations"""
    
    @staticmethod
    def create_trial_subscription(user, trial_plan_name="Free Trial"):
        """Create a free trial subscription for a user"""
        try:
            trial_plan = SubscriptionPlan.objects.get(
                name=trial_plan_name, 
                is_free_trial=True, 
                is_active=True
            )
        except SubscriptionPlan.DoesNotExist:
            # Create a default trial plan if it doesn't exist
            trial_plan = SubscriptionPlan.objects.create(
                name="Free Trial",
                description="7-day free trial to explore the platform",
                plan_type="monthly",
                price=Decimal('0.00'),
                currency="USD",
                api_call_limit=100,
                storage_limit=1073741824,  # 1GB
                team_size_limit=1,
                features=["Basic API testing", "Limited requests", "Standard support"],
                is_active=True,
                is_free_trial=True,
                trial_duration_days=7
            )
        
        # Check if user already has a subscription
        existing_subscription = UserSubscription.objects.filter(user=user).first()
        if existing_subscription and existing_subscription.is_active_subscription():
            raise ValueError("User already has an active subscription")
        
        # Calculate end date
        start_date = timezone.now()
        end_date = start_date + timedelta(days=trial_plan.trial_duration_days)
        
        # Create or update the subscription
        subscription, created = UserSubscription.objects.update_or_create(
            user=user,
            defaults={
                'plan': trial_plan,
                'status': 'trial',
                'start_date': start_date,
                'end_date': end_date,
                'is_recurring': False
            }
        )
        
        # Create user usage record if it doesn't exist
        UserUsage.objects.get_or_create(user=user)
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='trial_subscription',
            description=f'Subscribed to {trial_plan.name} trial',
            metadata={
                'plan_id': trial_plan.id,
                'trial_days': trial_plan.trial_duration_days
            }
        )
        
        return subscription
    
    @staticmethod
    def upgrade_subscription(user, new_plan_id):
        """Upgrade user's subscription to a new plan"""
        try:
            new_plan = SubscriptionPlan.objects.get(
                id=new_plan_id, 
                is_active=True,
                is_free_trial=False
            )
        except SubscriptionPlan.DoesNotExist:
            raise ValueError("Invalid subscription plan")
        
        try:
            current_subscription = user.subscription
        except UserSubscription.DoesNotExist:
            raise ValueError("User does not have an existing subscription")
        
        if not current_subscription.is_active_subscription():
            raise ValueError("Current subscription is not active")
        
        # Calculate new end date based on plan type
        start_date = timezone.now()
        if new_plan.plan_type == 'monthly':
            end_date = start_date + timedelta(days=30)
        else:  # yearly
            end_date = start_date + timedelta(days=365)
        
        # Update the subscription
        current_subscription.plan = new_plan
        current_subscription.status = 'active'
        current_subscription.start_date = start_date
        current_subscription.end_date = end_date
        current_subscription.is_recurring = True
        current_subscription.save()
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='subscription_upgrade',
            description=f'Upgraded from {current_subscription.plan.name} to {new_plan.name}',
            metadata={
                'old_plan_id': current_subscription.plan.id,
                'new_plan_id': new_plan.id,
                'new_price': str(new_plan.price)
            }
        )
        
        return current_subscription
    
    @staticmethod
    def cancel_subscription(user):
        """Cancel user's subscription"""
        try:
            subscription = user.subscription
        except UserSubscription.DoesNotExist:
            raise ValueError("User does not have a subscription")
        
        if subscription.status in ['cancelled', 'expired']:
            raise ValueError("Subscription is already cancelled or expired")
        
        subscription.status = 'cancelled'
        subscription.save()
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='subscription_cancelled',
            description=f'Cancelled subscription to {subscription.plan.name}',
            metadata={
                'plan_id': subscription.plan.id,
                'end_date': subscription.end_date.isoformat()
            }
        )
        
        return subscription
    
    @staticmethod
    def check_api_limit(user):
        """Check if user has exceeded their API call limit"""
        try:
            usage = user.usage
            subscription = user.subscription
            
            if subscription.is_active_subscription():
                return usage.api_calls_made < subscription.plan.api_call_limit
        except (UserUsage.DoesNotExist, UserSubscription.DoesNotExist):
            # If no subscription or usage, apply default limits
            try:
                usage = user.usage
                return usage.api_calls_made < 100  # Default limit
            except UserUsage.DoesNotExist:
                return True  # If no usage record, assume OK
        
        return False
    
    @staticmethod
    def record_api_call(user):
        """Record an API call for the user"""
        usage, created = UserUsage.objects.get_or_create(user=user)
        
        # Check if user can make another API call
        if not SubscriptionService.check_api_limit(user):
            raise ValueError("API call limit exceeded")
        
        usage.increment_api_call()
        return usage


class PaymentService:
    """Service class for handling payment-related operations"""
    
    @staticmethod
    def create_subscription_payment(user, subscription, amount, payment_method='card'):
        """Create a payment record for a subscription"""
        from apps.payment.models import PaymentGateway
        
        # Get the default payment gateway
        try:
            gateway = PaymentGateway.objects.filter(is_active=True).first()
            if not gateway:
                raise ValueError("No active payment gateway available")
        except PaymentGateway.DoesNotExist:
            raise ValueError("No payment gateway configured")
        
        # Generate transaction ID
        import uuid
        transaction_id = f"sub_{uuid.uuid4().hex[:16]}"
        
        # Calculate billing period
        billing_period_start = subscription.start_date
        billing_period_end = subscription.end_date
        
        # Create payment record
        payment = SubscriptionPayment.objects.create(
            user=user,
            subscription=subscription,
            amount=amount,
            currency=subscription.plan.currency,
            status='completed',  # For demo purposes, mark as completed
            payment_method=payment_method,
            transaction_id=transaction_id,
            billing_period_start=billing_period_start,
            billing_period_end=billing_period_end,
            gateway_response={
                'status': 'success',
                'transaction_id': transaction_id,
                'gateway': gateway.name
            }
        )
        
        # Create an invoice for the payment
        invoice_number = f"INV-{timezone.now().strftime('%Y%m%d')}-{payment.id:06d}"
        
        Invoice.objects.create(
            user=user,
            subscription_payment=payment,
            invoice_number=invoice_number,
            due_date=billing_period_end,
            amount=amount,
            currency=subscription.plan.currency,
            items=[
                {
                    'name': subscription.plan.name,
                    'description': subscription.plan.description,
                    'quantity': 1,
                    'unit_price': str(amount),
                    'total': str(amount)
                }
            ],
            tax_amount=Decimal('0.00'),
            total_amount=amount
        )
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='payment_completed',
            description=f'Payment completed for subscription: {subscription.plan.name}',
            metadata={
                'payment_id': payment.id,
                'amount': str(amount),
                'payment_method': payment_method
            }
        )
        
        return payment
    
    @staticmethod
    def process_refund(user, payment_id, reason):
        """Process a refund for a subscription payment"""
        try:
            payment = SubscriptionPayment.objects.get(
                id=payment_id,
                user=user,
                status='completed'
            )
        except SubscriptionPayment.DoesNotExist:
            raise ValueError("Payment not found or not eligible for refund")
        
        # Check if a refund already exists for this payment
        if Refund.objects.filter(subscription_payment=payment).exists():
            raise ValueError("Refund already requested for this payment")
        
        # Create refund record
        refund = Refund.objects.create(
            user=user,
            subscription_payment=payment,
            reason=reason,
            amount=payment.amount,
            status='pending'  # Needs admin approval
        )
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='refund_requested',
            description=f'Refund requested for payment {payment.transaction_id}',
            metadata={
                'payment_id': payment.id,
                'refund_id': refund.id,
                'amount': str(payment.amount)
            }
        )
        
        return refund


class UserService:
    """Service class for user-related operations"""
    
    @staticmethod
    def get_user_subscription_info(user):
        """Get comprehensive subscription info for a user"""
        try:
            subscription = user.subscription
        except UserSubscription.DoesNotExist:
            subscription = None
        
        try:
            usage = user.usage
        except UserUsage.DoesNotExist:
            usage = None
        
        # Calculate remaining days for active subscriptions
        days_remaining = None
        if subscription and subscription.is_active_subscription():
            days_remaining = subscription.days_remaining()
        
        return {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'date_joined': user.date_joined
            },
            'subscription': {
                'id': subscription.id if subscription else None,
                'plan_name': subscription.plan.name if subscription else None,
                'plan_description': subscription.plan.description if subscription else None,
                'status': subscription.status if subscription else None,
                'start_date': subscription.start_date if subscription else None,
                'end_date': subscription.end_date if subscription else None,
                'days_remaining': days_remaining,
                'is_active': subscription.is_active_subscription() if subscription else False,
                'api_call_limit': subscription.plan.api_call_limit if subscription else 100,
                'features': subscription.plan.features if subscription else []
            } if subscription else None,
            'usage': {
                'api_calls_made': usage.api_calls_made if usage else 0,
                'api_calls_remaining': (
                    subscription.plan.api_call_limit - usage.api_calls_made 
                    if subscription and usage else 100
                ),
                'storage_used': usage.storage_used if usage else 0,
                'last_updated': usage.last_updated if usage else None
            } if usage else None
        }


class SubscriptionService:
    """Service class for handling subscription-related operations"""
    
    @staticmethod
    def create_trial_subscription(user, trial_plan_name="Free Trial"):
        """Create a free trial subscription for a user"""
        try:
            trial_plan = SubscriptionPlan.objects.get(
                name=trial_plan_name, 
                is_free_trial=True, 
                is_active=True
            )
        except SubscriptionPlan.DoesNotExist:
            # Create a default trial plan if it doesn't exist
            trial_plan = SubscriptionPlan.objects.create(
                name="Free Trial",
                description="7-day free trial to explore the platform",
                plan_type="monthly",
                price=Decimal('0.00'),
                currency="USD",
                api_call_limit=100,
                storage_limit=1073741824,  # 1GB
                team_size_limit=1,
                features=["Basic API testing", "Limited requests", "Standard support"],
                is_active=True,
                is_free_trial=True,
                trial_duration_days=7
            )
        
        # Check if user already has a subscription
        existing_subscription = UserSubscription.objects.filter(user=user).first()
        if existing_subscription and existing_subscription.is_active_subscription():
            raise ValueError("User already has an active subscription")
        
        # Calculate end date
        start_date = timezone.now()
        end_date = start_date + timedelta(days=trial_plan.trial_duration_days)
        
        # Create or update the subscription
        subscription, created = UserSubscription.objects.update_or_create(
            user=user,
            defaults={
                'plan': trial_plan,
                'status': 'trial',
                'start_date': start_date,
                'end_date': end_date,
                'is_recurring': False
            }
        )
        
        # Create user usage record if it doesn't exist
        UserUsage.objects.get_or_create(user=user)
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='trial_subscription',
            description=f'Subscribed to {trial_plan.name} trial',
            metadata={
                'plan_id': trial_plan.id,
                'trial_days': trial_plan.trial_duration_days
            }
        )
        
        return subscription
    
    @staticmethod
    def upgrade_subscription(user, new_plan_id):
        """Upgrade user's subscription to a new plan"""
        try:
            new_plan = SubscriptionPlan.objects.get(
                id=new_plan_id, 
                is_active=True,
                is_free_trial=False
            )
        except SubscriptionPlan.DoesNotExist:
            raise ValueError("Invalid subscription plan")
        
        try:
            current_subscription = user.subscription
        except UserSubscription.DoesNotExist:
            raise ValueError("User does not have an existing subscription")
        
        if not current_subscription.is_active_subscription():
            raise ValueError("Current subscription is not active")
        
        # Calculate new end date based on plan type
        start_date = timezone.now()
        if new_plan.plan_type == 'monthly':
            end_date = start_date + timedelta(days=30)
        else:  # yearly
            end_date = start_date + timedelta(days=365)
        
        # Update the subscription
        current_subscription.plan = new_plan
        current_subscription.status = 'active'
        current_subscription.start_date = start_date
        current_subscription.end_date = end_date
        current_subscription.is_recurring = True
        current_subscription.save()
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='subscription_upgrade',
            description=f'Upgraded from {current_subscription.plan.name} to {new_plan.name}',
            metadata={
                'old_plan_id': current_subscription.plan.id,
                'new_plan_id': new_plan.id,
                'new_price': str(new_plan.price)
            }
        )
        
        return current_subscription
    
    @staticmethod
    def cancel_subscription(user):
        """Cancel user's subscription"""
        try:
            subscription = user.subscription
        except UserSubscription.DoesNotExist:
            raise ValueError("User does not have a subscription")
        
        if subscription.status in ['cancelled', 'expired']:
            raise ValueError("Subscription is already cancelled or expired")
        
        subscription.status = 'cancelled'
        subscription.save()
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='subscription_cancelled',
            description=f'Cancelled subscription to {subscription.plan.name}',
            metadata={
                'plan_id': subscription.plan.id,
                'end_date': subscription.end_date.isoformat()
            }
        )
        
        return subscription
    
    @staticmethod
    def check_api_limit(user):
        """Check if user has exceeded their API call limit"""
        try:
            usage = user.usage
            subscription = user.subscription
            
            if subscription.is_active_subscription():
                return usage.api_calls_made < subscription.plan.api_call_limit
        except (UserUsage.DoesNotExist, UserSubscription.DoesNotExist):
            # If no subscription or usage, apply default limits
            try:
                usage = user.usage
                return usage.api_calls_made < 100  # Default limit
            except UserUsage.DoesNotExist:
                return True  # If no usage record, assume OK
        
        return False
    
    @staticmethod
    def record_api_call(user):
        """Record an API call for the user"""
        usage, created = UserUsage.objects.get_or_create(user=user)
        
        # Check if user can make another API call
        if not SubscriptionService.check_api_limit(user):
            raise ValueError("API call limit exceeded")
        
        usage.increment_api_call()
        return usage


class PaymentService:
    """Service class for handling payment-related operations"""
    
    @staticmethod
    def create_subscription_payment(user, subscription, amount, payment_method='card'):
        """Create a payment record for a subscription"""
        from apps.payment.models import PaymentGateway
        
        # Get the default payment gateway
        try:
            gateway = PaymentGateway.objects.filter(is_active=True).first()
            if not gateway:
                raise ValueError("No active payment gateway available")
        except PaymentGateway.DoesNotExist:
            raise ValueError("No payment gateway configured")
        
        # Generate transaction ID
        import uuid
        transaction_id = f"sub_{uuid.uuid4().hex[:16]}"
        
        # Calculate billing period
        billing_period_start = subscription.start_date
        billing_period_end = subscription.end_date
        
        # Create payment record
        payment = SubscriptionPayment.objects.create(
            user=user,
            subscription=subscription,
            amount=amount,
            currency=subscription.plan.currency,
            status='completed',  # For demo purposes, mark as completed
            payment_method=payment_method,
            transaction_id=transaction_id,
            billing_period_start=billing_period_start,
            billing_period_end=billing_period_end,
            gateway_response={
                'status': 'success',
                'transaction_id': transaction_id,
                'gateway': gateway.name
            }
        )
        
        # Create an invoice for the payment
        invoice_number = f"INV-{timezone.now().strftime('%Y%m%d')}-{payment.id:06d}"
        
        Invoice.objects.create(
            user=user,
            subscription_payment=payment,
            invoice_number=invoice_number,
            due_date=billing_period_end,
            amount=amount,
            currency=subscription.plan.currency,
            items=[
                {
                    'name': subscription.plan.name,
                    'description': subscription.plan.description,
                    'quantity': 1,
                    'unit_price': str(amount),
                    'total': str(amount)
                }
            ],
            tax_amount=Decimal('0.00'),
            total_amount=amount
        )
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='payment_completed',
            description=f'Payment completed for subscription: {subscription.plan.name}',
            metadata={
                'payment_id': payment.id,
                'amount': str(amount),
                'payment_method': payment_method
            }
        )
        
        return payment
    
    @staticmethod
    def process_refund(user, payment_id, reason):
        """Process a refund for a subscription payment"""
        try:
            payment = SubscriptionPayment.objects.get(
                id=payment_id,
                user=user,
                status='completed'
            )
        except SubscriptionPayment.DoesNotExist:
            raise ValueError("Payment not found or not eligible for refund")
        
        # Check if a refund already exists for this payment
        if Refund.objects.filter(subscription_payment=payment).exists():
            raise ValueError("Refund already requested for this payment")
        
        # Create refund record
        refund = Refund.objects.create(
            user=user,
            subscription_payment=payment,
            reason=reason,
            amount=payment.amount,
            status='pending'  # Needs admin approval
        )
        
        # Log the activity
        UserActivity.objects.create(
            user=user,
            activity_type='refund_requested',
            description=f'Refund requested for payment {payment.transaction_id}',
            metadata={
                'payment_id': payment.id,
                'refund_id': refund.id,
                'amount': str(payment.amount)
            }
        )
        
        return refund


class UserService:
    """Service class for user-related operations"""
    
    @staticmethod
    def get_user_subscription_info(user):
        """Get comprehensive subscription info for a user"""
        try:
            subscription = user.subscription
        except UserSubscription.DoesNotExist:
            subscription = None
        
        try:
            usage = user.usage
        except UserUsage.DoesNotExist:
            usage = None
        
        # Calculate remaining days for active subscriptions
        days_remaining = None
        if subscription and subscription.is_active_subscription():
            days_remaining = subscription.days_remaining()
        
        return {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'date_joined': user.date_joined
            },
            'subscription': {
                'id': subscription.id if subscription else None,
                'plan_name': subscription.plan.name if subscription else None,
                'plan_description': subscription.plan.description if subscription else None,
                'status': subscription.status if subscription else None,
                'start_date': subscription.start_date if subscription else None,
                'end_date': subscription.end_date if subscription else None,
                'days_remaining': days_remaining,
                'is_active': subscription.is_active_subscription() if subscription else False,
                'api_call_limit': subscription.plan.api_call_limit if subscription else 100,
                'features': subscription.plan.features if subscription else []
            } if subscription else None,
            'usage': {
                'api_calls_made': usage.api_calls_made if usage else 0,
                'api_calls_remaining': (
                    subscription.plan.api_call_limit - usage.api_calls_made 
                    if subscription and usage else 100
                ),
                'storage_used': usage.storage_used if usage else 0,
                'last_updated': usage.last_updated if usage else None
            } if usage else None
        }