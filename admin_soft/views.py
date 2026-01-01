from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView, PasswordResetConfirmView
from admin_soft.forms import RegistrationForm, LoginForm, UserPasswordResetForm, UserSetPasswordForm, UserPasswordChangeForm
from django.contrib.auth import logout

# Create your views here.

from django.db.models import Sum
from apps.logs.models import ApiLog
from apps.accounts.models import UserSubscription, SubscriptionPayment
from django.contrib.auth.models import User

# Pages
def index(request):
  # Fetch Real Data
  total_users = User.objects.count()
  total_api_logs = ApiLog.objects.count()
  active_subs = UserSubscription.objects.filter(status='active').count()
  
  # Calculate Revenue
  revenue_data = SubscriptionPayment.objects.filter(status='completed').aggregate(Sum('amount'))
  total_revenue = revenue_data['amount__sum'] or 0

  # Fetch Latest Logs
  latest_logs = ApiLog.objects.order_by('-created_at')[:6]
  
  # Fetch Latest Errors
  latest_errors = ApiLog.objects.filter(is_success=False).order_by('-created_at')[:5]

  context = {
    'segment': 'dashboard',
    'total_users': total_users,
    'total_api_logs': total_api_logs,
    'active_subs': active_subs,
    'total_revenue': total_revenue,
    'logs': latest_logs,
    'errors': latest_errors,
  }
  return render(request, 'pages/index.html', context)

def billing(request):
  return render(request, 'pages/billing.html', { 'segment': 'billing' })

def tables(request):
  return render(request, 'pages/tables.html', { 'segment': 'tables' })

def vr(request):
  return render(request, 'pages/virtual-reality.html', { 'segment': 'virtual_reality' })

def rtl(request):
  return render(request, 'pages/rtl.html', { 'segment': 'rtl' })

def profile(request):
  return render(request, 'pages/profile.html', { 'segment': 'profile' })


# Authentication
class UserLoginView(LoginView):
  template_name = 'accounts/login.html'
  form_class = LoginForm

def register(request):
  if request.method == 'POST':
    form = RegistrationForm(request.POST)
    if form.is_valid():
      form.save()
      print('Account created successfully!')
      return redirect('/accounts/login/')
    else:
      print("Register failed!")
  else:
    form = RegistrationForm()

  context = { 'form': form }
  return render(request, 'accounts/register.html', context)

def logout_view(request):
  logout(request)
  return redirect('/accounts/login/')

class UserPasswordResetView(PasswordResetView):
  template_name = 'accounts/password_reset.html'
  form_class = UserPasswordResetForm

class UserPasswordResetConfirmView(PasswordResetConfirmView):
  template_name = 'accounts/password_reset_confirm.html'
  form_class = UserSetPasswordForm

class UserPasswordChangeView(PasswordChangeView):
  template_name = 'accounts/password_change.html'
  form_class = UserPasswordChangeForm