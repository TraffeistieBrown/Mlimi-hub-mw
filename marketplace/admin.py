from django.contrib import admin
from .models import Listing,ListingInteraction,SaleHistory
admin.site.register([Listing,ListingInteraction,SaleHistory])
