from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User,UserProfile,OtpRequestLog,AuditLog,GuestSession
@admin.register(User)
class HubUserAdmin(UserAdmin):
    ordering=('phone_number',); list_display=('phone_number','full_name','role','is_active','preferred_language'); search_fields=('phone_number','full_name','email')
    fieldsets=((None,{'fields':('phone_number','password')}),('Personal',{'fields':('full_name','email','date_of_birth','preferred_language','otp_channel_preference','role','phone_verified_at')}),('Security',{'fields':('failed_login_attempts','lockout_until','trial_used')}),('Permissions',{'fields':('is_active','is_staff','is_superuser','groups','user_permissions')}))
    add_fieldsets=((None,{'classes':('wide',),'fields':('phone_number','full_name','password1','password2')}),)
admin.site.register([UserProfile,OtpRequestLog,AuditLog,GuestSession])
