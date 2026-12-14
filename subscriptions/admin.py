from django.contrib import admin
from .models import *
admin.site.register([PackageDefinition,PackagePrice,Subscription,ScanTopUp,ListingBoost,Payment])
