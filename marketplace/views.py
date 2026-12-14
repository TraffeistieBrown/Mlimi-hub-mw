from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render,redirect,get_object_or_404
from subscriptions.decorators import require_feature
from .models import Listing,ListingInteraction,SaleHistory
from .forms import ListingForm
@login_required
@require_feature('marketplace')
def create(request):
 form=ListingForm(request.POST or None,request.FILES or None)
 if request.method=='POST' and form.is_valid():
  from subscriptions.decorators import current_subscription
  sub=current_subscription(request.user)
  if sub and sub.status=='trial' and Listing.objects.filter(seller=request.user).exists(): messages.error(request,'The free trial includes one listing only. Choose a package to publish more.')
  else:
   obj=form.save(commit=False); obj.seller=request.user; obj.save(); messages.success(request,'Your listing is now live.'); return redirect('marketplace:list')
 return render(request,'marketplace/form.html',{'form':form})
def listing_list(request):
 query=(request.GET.get('q') or request.GET.get('search') or '').strip()[:200]
 listings=Listing.objects.filter(status='active').select_related('seller')
 for term in query.split():
  listings=listings.filter(Q(title__icontains=term)|Q(category__icontains=term)|Q(description__icontains=term)|Q(district__icontains=term)|Q(seller__full_name__icontains=term))
 listings=list(listings)
 return render(request,'marketplace/list.html',{'listings':listings,'query':query,'result_count':len(listings)})
def detail(request,pk): return render(request,'marketplace/detail.html',{'item':get_object_or_404(Listing,pk=pk,status='active')})
@login_required
@require_feature('marketplace')
def mark_sold(request,pk):
 item=get_object_or_404(Listing,pk=pk,seller=request.user)
 if request.method=='POST':
  SaleHistory.objects.create(listing=item,seller=request.user,buyer_name=request.POST.get('buyer_name',''),quantity=request.POST.get('quantity') or None,amount_mwk=request.POST.get('amount_mwk') or None); item.status='sold'; item.save(update_fields=['status']); messages.success(request,'Sale recorded in your sales history.')
 return redirect('marketplace:list')
