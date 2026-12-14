from django.conf import settings
from django.db import models
from django.utils import timezone
class PackageDefinition(models.Model):
 code=models.CharField(max_length=20,unique=True); name=models.CharField(max_length=40); description=models.TextField(blank=True); is_active=models.BooleanField(default=True); monthly_scan_allowance=models.PositiveIntegerField(default=0)
 def __str__(self): return self.name
class PackagePrice(models.Model):
 package=models.ForeignKey(PackageDefinition,on_delete=models.CASCADE,related_name='prices'); duration=models.CharField(max_length=10,choices=[('daily','Daily'),('weekly','Weekly'),('monthly','Monthly'),('yearly','Yearly')]); days=models.PositiveIntegerField(); price_mwk=models.PositiveIntegerField(); enabled=models.BooleanField(default=True); updated_at=models.DateTimeField(auto_now=True)
 class Meta: unique_together=('package','duration')
class Subscription(models.Model):
 STATUS=[('trial','Trial'),('active','Active'),('grace','Grace'),('expired','Expired'),('suspended','Suspended')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='subscriptions'); package=models.ForeignKey(PackageDefinition,on_delete=models.PROTECT); duration=models.CharField(max_length=10,default='monthly'); start_date=models.DateTimeField(default=timezone.now); end_date=models.DateTimeField(); status=models.CharField(max_length=12,choices=STATUS,default='trial'); price_paid_mwk=models.PositiveIntegerField(default=0); payment_reference=models.CharField(max_length=120,blank=True)
 class Meta: ordering=['-end_date']
class ScanTopUp(models.Model):
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='scan_topups'); scans_remaining=models.PositiveIntegerField(); valid_until=models.DateTimeField(); purchased_at=models.DateTimeField(auto_now_add=True)
class ListingBoost(models.Model):
 listing=models.ForeignKey('marketplace.Listing',on_delete=models.CASCADE); boost_type=models.CharField(max_length=20); start_at=models.DateTimeField(); end_at=models.DateTimeField(); price_mwk=models.PositiveIntegerField()
class Payment(models.Model):
 STATUS=[('pending','Pending'),('verified','Verified'),('failed','Failed'),('refunded','Refunded')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); amount_mwk=models.PositiveIntegerField(); provider=models.CharField(max_length=30,default='PayChangu'); provider_reference=models.CharField(max_length=120,unique=True); status=models.CharField(max_length=12,choices=STATUS,default='pending'); webhook_payload=models.JSONField(default=dict,blank=True); created_at=models.DateTimeField(auto_now_add=True); verified_at=models.DateTimeField(null=True,blank=True)
