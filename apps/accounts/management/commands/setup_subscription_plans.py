from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from apps.accounts.models import SubscriptionPlan, UserSubscription
from apps.accounts.services import SubscriptionService


class Command(BaseCommand):
    help = 'Create default subscription plans and assign free trials to existing users'

    def handle(self, *args, **options):
        self.stdout.write('Creating default subscription plans...')
        
        # Create Free Trial Plan
        trial_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Free Trial',
            defaults={
                'description': '7-day free trial to explore the platform',
                'plan_type': 'monthly',
                'price': Decimal('0.00'),
                'currency': 'USD',
                'api_call_limit': 100,
                'storage_limit': 1073741824,  # 1GB
                'team_size_limit': 1,
                'features': ['Basic API testing', 'Limited requests', 'Standard support'],
                'is_active': True,
                'is_free_trial': True,
                'trial_duration_days': 7
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Free Trial plan: {trial_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Free Trial plan already exists: {trial_plan.name}')
            )
        
        # Create Basic Monthly Plan
        basic_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Basic Monthly',
            defaults={
                'description': 'Basic monthly subscription with essential features',
                'plan_type': 'monthly',
                'price': Decimal('29.99'),
                'currency': 'USD',
                'api_call_limit': 10000,
                'storage_limit': 10737418240,  # 10GB
                'team_size_limit': 3,
                'features': [
                    'API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 3)',
                    'Basic monitoring',
                    'Email support'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Basic Monthly plan: {basic_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Basic Monthly plan already exists: {basic_plan.name}')
            )
        
        # Create Pro Monthly Plan
        pro_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Pro Monthly',
            defaults={
                'description': 'Professional monthly subscription with advanced features',
                'plan_type': 'monthly',
                'price': Decimal('99.99'),
                'currency': 'USD',
                'api_call_limit': 100000,
                'storage_limit': 107374182400,  # 100GB
                'team_size_limit': 10,
                'features': [
                    'Advanced API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 10)',
                    'Advanced monitoring',
                    'Priority support',
                    'API documentation generation',
                    'Mock server capabilities'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Pro Monthly plan: {pro_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Pro Monthly plan already exists: {pro_plan.name}')
            )
        
        # Create Enterprise Yearly Plan
        enterprise_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Enterprise Yearly',
            defaults={
                'description': 'Enterprise yearly subscription with all features',
                'plan_type': 'yearly',
                'price': Decimal('999.99'),
                'currency': 'USD',
                'api_call_limit': 1000000,
                'storage_limit': 1099511627776,  # 1TB
                'team_size_limit': 50,
                'features': [
                    'Unlimited API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 50)',
                    'Advanced monitoring',
                    '24/7 dedicated support',
                    'API documentation generation',
                    'Mock server capabilities',
                    'Custom integrations',
                    'SLA guarantees'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Enterprise Yearly plan: {enterprise_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Enterprise Yearly plan already exists: {enterprise_plan.name}')
            )
        
        # Assign free trial to existing users without subscriptions
        users_without_sub = User.objects.exclude(
            id__in=UserSubscription.objects.values_list('user_id', flat=True)
        )
        
        assigned_count = 0
        for user in users_without_sub:
            try:
                SubscriptionService.create_trial_subscription(user)
                assigned_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Assigned free trial to user: {user.username}')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Failed to assign trial to {user.username}: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {assigned_count} trial subscriptions for existing users'
            )
        )
        
        self.stdout.write(
            self.style.SUCCESS('Default subscription plans setup completed!')
        )


class Command(BaseCommand):
    help = 'Create default subscription plans and assign free trials to existing users'

    def handle(self, *args, **options):
        self.stdout.write('Creating default subscription plans...')
        
        # Create Free Trial Plan
        trial_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Free Trial',
            defaults={
                'description': '7-day free trial to explore the platform',
                'plan_type': 'monthly',
                'price': Decimal('0.00'),
                'currency': 'USD',
                'api_call_limit': 100,
                'storage_limit': 1073741824,  # 1GB
                'team_size_limit': 1,
                'features': ['Basic API testing', 'Limited requests', 'Standard support'],
                'is_active': True,
                'is_free_trial': True,
                'trial_duration_days': 7
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Free Trial plan: {trial_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Free Trial plan already exists: {trial_plan.name}')
            )
        
        # Create Basic Monthly Plan
        basic_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Basic Monthly',
            defaults={
                'description': 'Basic monthly subscription with essential features',
                'plan_type': 'monthly',
                'price': Decimal('29.99'),
                'currency': 'USD',
                'api_call_limit': 10000,
                'storage_limit': 10737418240,  # 10GB
                'team_size_limit': 3,
                'features': [
                    'API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 3)',
                    'Basic monitoring',
                    'Email support'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Basic Monthly plan: {basic_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Basic Monthly plan already exists: {basic_plan.name}')
            )
        
        # Create Pro Monthly Plan
        pro_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Pro Monthly',
            defaults={
                'description': 'Professional monthly subscription with advanced features',
                'plan_type': 'monthly',
                'price': Decimal('99.99'),
                'currency': 'USD',
                'api_call_limit': 100000,
                'storage_limit': 107374182400,  # 100GB
                'team_size_limit': 10,
                'features': [
                    'Advanced API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 10)',
                    'Advanced monitoring',
                    'Priority support',
                    'API documentation generation',
                    'Mock server capabilities'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Pro Monthly plan: {pro_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Pro Monthly plan already exists: {pro_plan.name}')
            )
        
        # Create Enterprise Yearly Plan
        enterprise_plan, created = SubscriptionPlan.objects.get_or_create(
            name='Enterprise Yearly',
            defaults={
                'description': 'Enterprise yearly subscription with all features',
                'plan_type': 'yearly',
                'price': Decimal('999.99'),
                'currency': 'USD',
                'api_call_limit': 1000000,
                'storage_limit': 1099511627776,  # 1TB
                'team_size_limit': 50,
                'features': [
                    'Unlimited API testing',
                    'Unlimited collections',
                    'Team collaboration (up to 50)',
                    'Advanced monitoring',
                    '24/7 dedicated support',
                    'API documentation generation',
                    'Mock server capabilities',
                    'Custom integrations',
                    'SLA guarantees'
                ],
                'is_active': True,
                'is_free_trial': False,
                'trial_duration_days': 0
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created Enterprise Yearly plan: {enterprise_plan.name}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Enterprise Yearly plan already exists: {enterprise_plan.name}')
            )
        
        # Assign free trial to existing users without subscriptions
        users_without_sub = User.objects.exclude(
            id__in=UserSubscription.objects.values_list('user_id', flat=True)
        )
        
        assigned_count = 0
        for user in users_without_sub:
            try:
                SubscriptionService.create_trial_subscription(user)
                assigned_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Assigned free trial to user: {user.username}')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Failed to assign trial to {user.username}: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {assigned_count} trial subscriptions for existing users'
            )
        )
        
        self.stdout.write(
            self.style.SUCCESS('Default subscription plans setup completed!')
        )