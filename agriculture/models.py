from django.conf import settings
from django.db import models
class Crop(models.Model):
    name=models.CharField(max_length=100,unique=True); scientific_name=models.CharField(max_length=120,blank=True); category=models.CharField(max_length=50,default='Field crop'); description=models.TextField(blank=True); is_ai_supported=models.BooleanField(default=False); image=models.ImageField(upload_to='catalog/crops/',blank=True)
    def __str__(self): return self.name
class AnimalSpecies(models.Model):
    name=models.CharField(max_length=100,unique=True); scientific_name=models.CharField(max_length=120,blank=True); category=models.CharField(max_length=50,default='Livestock'); description=models.TextField(blank=True); is_ai_supported=models.BooleanField(default=False); image=models.ImageField(upload_to='catalog/animals/',blank=True)
    def __str__(self): return self.name
class CropRecord(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='crop_records'); crop=models.ForeignKey(Crop,on_delete=models.PROTECT); field_name=models.CharField(max_length=120,blank=True); variety=models.CharField(max_length=120,blank=True); planting_date=models.DateField(null=True,blank=True); expected_harvest=models.DateField(null=True,blank=True); actual_harvest=models.DateField(null=True,blank=True); quantity_harvested=models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True); unit=models.CharField(max_length=30,default='kg'); notes=models.TextField(blank=True); updated_at=models.DateTimeField(auto_now=True); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
class LivestockRecord(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='livestock_records'); species=models.ForeignKey(AnimalSpecies,on_delete=models.PROTECT); animal_group_id=models.CharField(max_length=100,blank=True); breed=models.CharField(max_length=100,blank=True); quantity=models.PositiveIntegerField(default=1); acquisition_date=models.DateField(null=True,blank=True); notes=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
class ExpenseIncome(models.Model):
    KIND=[('expense','Expense'),('income','Income')]; user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); kind=models.CharField(max_length=10,choices=KIND); category=models.CharField(max_length=80); amount_mwk=models.DecimalField(max_digits=14,decimal_places=2); transaction_date=models.DateField(); notes=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
class HarvestStock(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); crop=models.ForeignKey(Crop,on_delete=models.PROTECT); quantity=models.DecimalField(max_digits=12,decimal_places=2); unit=models.CharField(max_length=30,default='kg'); storage_location=models.CharField(max_length=120,blank=True); quantity_sold=models.DecimalField(max_digits=12,decimal_places=2,default=0); created_at=models.DateTimeField(auto_now_add=True)
class DiseaseEvent(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); subject_type=models.CharField(max_length=10,choices=[('crop','Crop'),('animal','Animal')]); subject_name=models.CharField(max_length=100); event_date=models.DateField(); symptoms=models.TextField(); action_taken=models.TextField(blank=True); outcome=models.TextField(blank=True); scan=models.ForeignKey('scanner.ScanResult',null=True,blank=True,on_delete=models.SET_NULL); created_at=models.DateTimeField(auto_now_add=True)
class DiaryNote(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); title=models.CharField(max_length=150); body=models.TextField(); photo=models.ImageField(upload_to='diary/',blank=True); created_at=models.DateTimeField(auto_now_add=True)
class CropCalendarEntry(models.Model):
    crop=models.ForeignKey(Crop,on_delete=models.CASCADE); district=models.CharField(max_length=80,blank=True); activity=models.CharField(max_length=100); start_month=models.PositiveSmallIntegerField(); end_month=models.PositiveSmallIntegerField(); notes=models.TextField(blank=True); language=models.CharField(max_length=2,default='en')
