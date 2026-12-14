from django.contrib.auth.backends import ModelBackend
from django.utils import timezone
from .models import User
class PhoneOrEmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        identifier=username or kwargs.get('phone_number')
        if not identifier or not password: return None
        user=User.objects.filter(phone_number=identifier).first() or User.objects.filter(email__iexact=identifier).first()
        if user and user.lockout_until and user.lockout_until>timezone.now(): return None
        if user and user.check_password(password) and self.user_can_authenticate(user):
            user.failed_login_attempts=0; user.lockout_until=None; user.save(update_fields=['failed_login_attempts','lockout_until']); return user
        if user:
            user.failed_login_attempts += 1
            if user.failed_login_attempts>=5:
                from datetime import timedelta
                user.lockout_until=timezone.now()+timedelta(minutes=min(60,5*(user.failed_login_attempts-4)))
            user.save(update_fields=['failed_login_attempts','lockout_until'])
        return None
