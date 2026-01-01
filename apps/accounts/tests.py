from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from apps.accounts.models import (
    SubscriptionPlan, UserSubscription, UserUsage
)


class SubscriptionTestCase(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create a test subscription plan
        self.plan = SubscriptionPlan.objects.create(
            name='Test Plan',
            description='A test subscription plan',
            plan_type='monthly',
            price=Decimal('29.99'),
            currency='USD',
            api_call_limit=1000,
            storage_limit=1073741824,
            team_size_limit=1,
            features=['Feature 1', 'Feature 2'],
            is_active=True,
            is_free_trial=False,
            trial_duration_days=0
        )

    def test_user_can_subscribe(self):
        """Test that a user can subscribe to a plan"""
        subscription = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            status='active',
            start_date=timezone.now(),
            end_date=timezone.now() + timezone.timedelta(days=30)
        )
        
        self.assertEqual(subscription.user, self.user)
        self.assertEqual(subscription.plan, self.plan)
        self.assertEqual(subscription.status, 'active')
        self.assertTrue(subscription.is_active_subscription())

    def test_user_usage_creation(self):
        """Test that user usage is created properly"""
        usage = UserUsage.objects.create(user=self.user)
        
        self.assertEqual(usage.user, self.user)
        self.assertEqual(usage.api_calls_made, 0)
        
        # Test incrementing API calls
        usage.increment_api_call()
        self.assertEqual(usage.api_calls_made, 1)
        
        # Test that it doesn't exceed plan limits
        # Create subscription to test limits
        subscription = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            status='active',
            start_date=timezone.now(),
            end_date=timezone.now() + timezone.timedelta(days=30)
        )
        
        # Set API calls to the limit
        usage.api_calls_made = 1000
        usage.save()
        
        # Should not be able to make another API call
        self.assertFalse(usage.can_make_api_call())



    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create a test subscription plan
        self.plan = SubscriptionPlan.objects.create(
            name='Test Plan',
            description='A test subscription plan',
            plan_type='monthly',
            price=Decimal('29.99'),
            currency='USD',
            api_call_limit=1000,
            storage_limit=1073741824,
            team_size_limit=1,
            features=['Feature 1', 'Feature 2'],
            is_active=True,
            is_free_trial=False,
            trial_duration_days=0
        )

    def test_user_can_subscribe(self):
        """Test that a user can subscribe to a plan"""
        subscription = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            status='active',
            start_date=timezone.now(),
            end_date=timezone.now() + timezone.timedelta(days=30)
        )
        
        self.assertEqual(subscription.user, self.user)
        self.assertEqual(subscription.plan, self.plan)
        self.assertEqual(subscription.status, 'active')
        self.assertTrue(subscription.is_active_subscription())

    def test_user_usage_creation(self):
        """Test that user usage is created properly"""
        usage = UserUsage.objects.create(user=self.user)
        
        self.assertEqual(usage.user, self.user)
        self.assertEqual(usage.api_calls_made, 0)
        
        # Test incrementing API calls
        usage.increment_api_call()
        self.assertEqual(usage.api_calls_made, 1)
        
        # Test that it doesn't exceed plan limits
        # Create subscription to test limits
        subscription = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            status='active',
            start_date=timezone.now(),
            end_date=timezone.now() + timezone.timedelta(days=30)
        )
        
        # Set API calls to the limit
        usage.api_calls_made = 1000
        usage.save()
        
        # Should not be able to make another API call
        self.assertFalse(usage.can_make_api_call())