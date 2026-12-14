from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.utils.translation import get_language
from agriculture.models import Crop,AnimalSpecies
from agriculture.season import calendar_rows
from agriculture.weather_service import fetch_weather, WeatherUnavailable, DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from marketplace.models import Listing
from scanner.models import ScanResult
from subscriptions.models import PackageDefinition
from subscriptions.decorators import current_subscription

def home(request): return render(request,'core/home.html',{'listings':Listing.objects.filter(status='active')[:6],'packages':PackageDefinition.objects.filter(is_active=True)})
@login_required
def dashboard(request):
 today=timezone.localdate()
 rows,_starter=calendar_rows(today.month,(get_language() or 'en')[:2])
 try:
  weather=fetch_weather(DEFAULT_LATITUDE,DEFAULT_LONGITUDE,timeout=4)
 except WeatherUnavailable:
  weather=None
 return render(request,'core/dashboard.html',{'subscription':current_subscription(request.user),'crop_count':request.user.crop_records.count(),'animal_count':request.user.livestock_records.count(),'scan_count':ScanResult.objects.filter(user=request.user).count(),'recent_scans':ScanResult.objects.filter(user=request.user)[:5],'weather':weather,'in_season':[row for row in rows if row['active']][:6],'current_month_name':today.strftime('%B')})
def about(request): return render(request,'core/about.html')
