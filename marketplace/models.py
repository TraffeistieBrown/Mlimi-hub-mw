from django.conf import settings
from django.db import models
class Listing(models.Model):
 seller=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='listings'); title=models.CharField(max_length=160); category=models.CharField(max_length=80); description=models.TextField(); quantity=models.DecimalField(max_digits=12,decimal_places=2); unit=models.CharField(max_length=30,default='kg'); price_mwk=models.PositiveIntegerField(); district=models.CharField(max_length=80); photo=models.ImageField(upload_to='marketplace/',blank=True); status=models.CharField(max_length=12,choices=[('active','Active'),('sold','Sold'),('hidden','Hidden')],default='active'); created_at=models.DateTimeField(auto_now_add=True)
 class Meta: ordering=['-created_at']
 def __str__(self): return self.title
class ListingInteraction(models.Model):
 listing=models.ForeignKey(Listing,on_delete=models.CASCADE,related_name='interactions'); guest=models.ForeignKey('accounts.GuestSession',null=True,blank=True,on_delete=models.SET_NULL); farmer=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL); kind=models.CharField(max_length=10,choices=[('like','Like'),('comment','Comment')]); comment=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
class SaleHistory(models.Model):
 listing=models.ForeignKey(Listing,on_delete=models.SET_NULL,null=True); seller=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); buyer_name=models.CharField(max_length=120,blank=True); quantity=models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True); amount_mwk=models.PositiveIntegerField(null=True,blank=True); sold_at=models.DateTimeField(auto_now_add=True)
