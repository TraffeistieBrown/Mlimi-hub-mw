from django.contrib.auth.decorators import login_required
from django.shortcuts import render,redirect
from django.contrib import messages
from .models import CommunityPost
@login_required
def feed(request): return render(request,'community/feed.html',{'posts':CommunityPost.objects.filter(is_hidden=False).select_related('author')})
@login_required
def create(request):
 if request.method=='POST':
  from subscriptions.decorators import current_subscription
  sub=current_subscription(request.user)
  if not sub: messages.error(request,'An active package or trial is required to post.'); return redirect('community:feed')
  if sub.package.code in ['SELL','SCAN'] and CommunityPost.objects.filter(author=request.user,created_at__gte=__import__('django.utils.timezone',fromlist=['now']).now()-__import__('datetime').timedelta(days=7)).count()>=3: messages.error(request,'Your package allows 3 community posts per rolling 7 days.'); return redirect('community:feed')
  CommunityPost.objects.create(author=request.user,title=request.POST.get('title',''),body=request.POST.get('body',''),photo=request.FILES.get('photo'),voice_note=request.FILES.get('voice_note')); messages.success(request,'Post published.')
 return redirect('community:feed')
