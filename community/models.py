from django.conf import settings
from django.db import models
class CommunityPost(models.Model):
 author=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='community_posts'); title=models.CharField(max_length=160,blank=True); body=models.TextField(); photo=models.ImageField(upload_to='community/',blank=True); voice_note=models.FileField(upload_to='community/voice/',blank=True); created_at=models.DateTimeField(auto_now_add=True); is_hidden=models.BooleanField(default=False)
 class Meta: ordering=['-created_at']
class PostInteraction(models.Model):
 post=models.ForeignKey(CommunityPost,on_delete=models.CASCADE,related_name='interactions'); user=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL); guest_name=models.CharField(max_length=120,blank=True); kind=models.CharField(max_length=10,choices=[('like','Like'),('comment','Comment')]); body=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
class ModerationReport(models.Model):
 reporter=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL); post=models.ForeignKey(CommunityPost,null=True,blank=True,on_delete=models.SET_NULL); reason=models.TextField(); status=models.CharField(max_length=20,default='pending'); created_at=models.DateTimeField(auto_now_add=True)
