from django.conf import settings
from django.db import models
class KnowledgeLibraryEntry(models.Model):
 CATEGORY=[('crop','Crop'),('animal','Animal')]
 category=models.CharField(max_length=10,choices=CATEGORY); subject_name=models.CharField(max_length=100); common_name=models.CharField(max_length=150); scientific_name=models.CharField(max_length=150,blank=True); condition_type=models.CharField(max_length=50); symptoms=models.TextField(); possible_causes=models.TextField(blank=True); prevention=models.TextField(); organic_management=models.TextField(blank=True); image=models.ImageField(upload_to='knowledge/',blank=True); language=models.CharField(max_length=2,choices=[('en','English'),('ny','Chichewa')],default='en'); expert_reviewed=models.BooleanField(default=False); reviewed_at=models.DateField(null=True,blank=True)
 def __str__(self): return f'{self.subject_name}: {self.common_name}'
