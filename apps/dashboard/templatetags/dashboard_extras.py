from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)

@register.simple_tag
def get_total_users():
    from django.contrib.auth.models import User
    return User.objects.count()

@register.simple_tag
def get_total_logs():
    from apps.logs.models import ApiLog
    return ApiLog.objects.count()

@register.simple_tag
def get_active_subs():
    from apps.accounts.models import UserSubscription
    return UserSubscription.objects.filter(status='active').count()

@register.simple_tag
def get_total_revenue():
    from apps.accounts.models import SubscriptionPayment
    from django.db.models import Sum
    revenue = SubscriptionPayment.objects.filter(status='completed').aggregate(Sum('amount'))
    return revenue['amount__sum'] or 0
