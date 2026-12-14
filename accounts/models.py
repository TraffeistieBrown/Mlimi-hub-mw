from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
class UserManager(BaseUserManager):
    use_in_migrations=True
    def _create_user(self, phone_number, password, **extra):
        if not phone_number: raise ValueError('A phone number is required')
        user=self.model(phone_number=phone_number, **extra); user.set_password(password); user.save(using=self._db); return user
    def create_user(self, phone_number, password=None, **extra): extra.setdefault('is_staff',False); extra.setdefault('is_superuser',False); return self._create_user(phone_number,password,**extra)
    def create_superuser(self, phone_number, password=None, **extra): extra.setdefault('is_staff',True); extra.setdefault('is_superuser',True); extra.setdefault('role','SUPERADMIN'); return self._create_user(phone_number,password,**extra)
class User(AbstractUser):
    username=None
    phone_number=models.CharField(max_length=20,unique=True)
    email=models.EmailField(blank=True,null=True,unique=True)
    full_name=models.CharField(max_length=150)
    photo=models.ImageField(upload_to='profiles/',blank=True)
    date_of_birth=models.DateField(null=True,blank=True)
    preferred_language=models.CharField(max_length=2,choices=[('en','English'),('ny','Chichewa')],default='en')
    otp_channel_preference=models.CharField(max_length=10,choices=[('sms','SMS'),('whatsapp','WhatsApp'),('email','Email')],default='sms')
    role=models.CharField(max_length=20,choices=[('FARMER','Farmer'),('AGRI_EXPERT','Agricultural expert'),('VET_EXPERT','Veterinary expert'),('MODERATOR','Moderator'),('FINANCE','Finance administrator'),('SUPERADMIN','Super administrator')],default='FARMER')
    failed_login_attempts=models.PositiveSmallIntegerField(default=0)
    lockout_until=models.DateTimeField(null=True,blank=True)
    trial_used=models.BooleanField(default=False)
    phone_verified_at=models.DateTimeField(null=True,blank=True)
    USERNAME_FIELD='phone_number'; REQUIRED_FIELDS=['full_name']
    objects=UserManager()
    def __str__(self): return self.full_name or self.phone_number
    @property
    def package_name(self):
        sub=self.subscriptions.filter(status__in=['active','trial','grace']).order_by('-end_date').first()
        return sub.package.name if sub else 'Expired'
class UserProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')
    district=models.CharField(max_length=80,blank=True); traditional_authority=models.CharField(max_length=100,blank=True); village=models.CharField(max_length=100,blank=True)
    farm_name=models.CharField(max_length=120,blank=True); farm_size_hectares=models.DecimalField(max_digits=9,decimal_places=2,null=True,blank=True)
    main_crops=models.ManyToManyField('agriculture.Crop',blank=True); main_livestock=models.ManyToManyField('agriculture.AnimalSpecies',blank=True)
    location_lat=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True); location_lng=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True)
    consent_version=models.CharField(max_length=20,blank=True); consent_date=models.DateTimeField(null=True,blank=True)
    def __str__(self): return f'{self.user} profile'
class OtpRequestLog(models.Model):
    PURPOSE=[('register','Registration'),('recover','Recovery'),('guest','Guest verification'),('sensitive','Sensitive action')]
    phone_number=models.CharField(max_length=20,db_index=True); channel=models.CharField(max_length=10); purpose=models.CharField(max_length=12,choices=PURPOSE); requested_at=models.DateTimeField(default=timezone.now); ip_address=models.GenericIPAddressField(null=True,blank=True); was_sent=models.BooleanField(default=False)
    class Meta: indexes=[models.Index(fields=['phone_number','requested_at'])]
class OtpCode(models.Model):
    phone_number=models.CharField(max_length=20,db_index=True); code_hash=models.CharField(max_length=128); purpose=models.CharField(max_length=12); expires_at=models.DateTimeField(); used_at=models.DateTimeField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)
class GuestSession(models.Model):
    name=models.CharField(max_length=120); phone_number=models.CharField(max_length=20); phone_verified_at=models.DateTimeField(null=True,blank=True); preferred_language=models.CharField(max_length=2,choices=[('en','English'),('ny','Chichewa')],default='en'); created_at=models.DateTimeField(auto_now_add=True); is_blocked=models.BooleanField(default=False)
class AuditLog(models.Model):
    actor=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL); action=models.CharField(max_length=120); object_type=models.CharField(max_length=80,blank=True); object_id=models.CharField(max_length=80,blank=True); old_value=models.JSONField(default=dict,blank=True); new_value=models.JSONField(default=dict,blank=True); ip_address=models.GenericIPAddressField(null=True,blank=True); timestamp=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-timestamp']
