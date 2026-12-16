from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from django.utils import timezone
from .models import Subscription
FEATURE_PACKAGES={'marketplace':{'SELL','COMPLETE'},'scanner':{'SCAN','COMPLETE'},'records':{'COMPLETE'},'weather':{'COMPLETE'},'library':{'COMPLETE'},'calendar':{'COMPLETE'},'early_warning':{'COMPLETE'}}
TRIAL_FEATURES={'marketplace','scanner','community_read','records','weather','calendar','library','early_warning'}
def current_subscription(user):
 return user.subscriptions.filter(status__in=['active','trial','grace'],end_date__gte=timezone.now()).select_related('package').first()
def has_feature(user,feature):
 if not user.is_authenticated:return False
 sub=current_subscription(user)
 if not sub:return False
 if sub.status=='trial': return feature in TRIAL_FEATURES
 return sub.package.code in FEATURE_PACKAGES.get(feature,set())
def require_feature(feature):
 def deco(view):
  @wraps(view)
  def wrapped(request,*args,**kwargs):
   if not has_feature(request.user,feature): messages.warning(request,'This feature is not included in your current package. Please view the available Mlimi Hub plans.'); return redirect('subscriptions:plans')
   return view(request,*args,**kwargs)
  return wrapped
 return deco
