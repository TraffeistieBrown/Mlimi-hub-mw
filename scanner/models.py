from django.conf import settings
from django.db import models
class ScanResult(models.Model):
 STATUS=[('healthy','Healthy'),('vulnerable','Vulnerable'),('unhealthy','Unhealthy'),('unable_to_determine','Unable to determine')]
 CATEGORY=[('crop','Crop'),('animal','Animal')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='scans'); image=models.FileField(upload_to='scans/%Y/%m/'); category=models.CharField(max_length=10,choices=CATEGORY); subject_name=models.CharField(max_length=100); predicted_label=models.CharField(max_length=150,blank=True); confidence=models.FloatField(default=0); status=models.CharField(max_length=24,choices=STATUS,default='unable_to_determine'); model_version=models.CharField(max_length=60,default='not-configured'); guidance_text=models.TextField(blank=True); progress_parent=models.ForeignKey('self',null=True,blank=True,on_delete=models.SET_NULL); feedback_text=models.TextField(blank=True); language_used=models.CharField(max_length=2,default='en'); consent_for_aggregate=models.BooleanField(default=False); latitude=models.FloatField(null=True,blank=True); longitude=models.FloatField(null=True,blank=True); location_accuracy_m=models.FloatField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)
 @property
 def is_document(self):
  name=(self.image.name or '').lower()
  return name.endswith(('.pdf','.doc','.docx','.txt'))
 @property
 def has_device_location(self):
  return self.latitude is not None and self.longitude is not None
 class Meta: ordering=['-created_at']
class ExpertRequest(models.Model):
 scan=models.ForeignKey(ScanResult,on_delete=models.CASCADE,related_name='expert_requests'); user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); question=models.TextField(); status=models.CharField(max_length=20,default='pending'); response=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
