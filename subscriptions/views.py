from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render,redirect
from django.utils import timezone
from django.db import transaction
from .models import PackageDefinition,PackagePrice,Subscription
from .decorators import current_subscription
from accounts.models import AuditLog
@login_required
def trial_or_plans(request):
 if request.method=='POST' and request.POST.get('action')=='trial':
  sub=current_subscription(request.user)
  if sub and sub.status!='trial': messages.info(request,'You already have an active package, so no trial is needed.'); return redirect('subscriptions:plans')
  if sub: messages.info(request,'You are already on your free trial.'); return redirect('subscriptions:plans')
  if request.user.trial_used: messages.error(request,'Your verified phone has already used the free trial.')
  else:
   package=PackageDefinition.objects.filter(code='COMPLETE').first()
   if package:
    Subscription.objects.create(user=request.user,package=package,duration='trial',start_date=timezone.now(),end_date=timezone.now()+timedelta(days=7),status='trial'); request.user.trial_used=True; request.user.save(update_fields=['trial_used']); messages.success(request,'Your 7-day trial has started: 3 scans and 1 listing are available.'); return redirect('core:dashboard')
 return render(request,'subscriptions/plans.html',{'packages':PackageDefinition.objects.filter(is_active=True),'prices':PackagePrice.objects.filter(enabled=True)})
def plans(request): return render(request,'subscriptions/plans.html',{'packages':PackageDefinition.objects.filter(is_active=True),'prices':PackagePrice.objects.filter(enabled=True)})
@login_required
def subscribe(request,price_id):
 price=PackagePrice.objects.select_related('package').get(pk=price_id,enabled=True)
 # Payment intent only. Never activate from a screenshot or browser redirect.
 messages.info(request,f'Payment initiation for {price.package.name} (MWK {price.price_mwk}) must be completed through the configured PayChangu integration. No subscription has been activated.')
 return redirect('subscriptions:plans')
