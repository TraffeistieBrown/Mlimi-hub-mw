import hashlib, secrets, logging
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from .models import OtpRequestLog, OtpCode

logger = logging.getLogger(__name__)

class OtpLimitError(Exception): pass

@transaction.atomic
def issue_otp(phone, channel, purpose, ip=None, email=None):
    now=timezone.localtime(); start=now.replace(hour=0,minute=0,second=0,microsecond=0); end=start+timedelta(days=1)
    count=OtpRequestLog.objects.select_for_update().filter(phone_number=phone,requested_at__gte=start,requested_at__lt=end).count()
    if count>=10: raise OtpLimitError('You have reached the daily limit of 10 verification codes. Please try again tomorrow or contact support.')
    code=f'{secrets.randbelow(1000000):06d}'; log=OtpRequestLog.objects.create(phone_number=phone,channel=channel,purpose=purpose,ip_address=ip,was_sent=False)
    OtpCode.objects.filter(phone_number=phone,purpose=purpose,used_at__isnull=True).update(used_at=now)
    OtpCode.objects.create(phone_number=phone,code_hash=hashlib.sha256(code.encode()).hexdigest(),purpose=purpose,expires_at=now+timedelta(minutes=5))
    # Console/email are development adapters. Wire approved SMS and WhatsApp providers before production.
    if channel=='email' and email:
        try:
            send_mail(
                'Your Mlimi Hub verification code',
                f'Your code is {code}. It expires in 5 minutes.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False
            )
            logger.info(f"OTP email sent to {email}")
        except Exception as e:
            logger.error(f"Failed to send OTP email to {email}: {e}")
            log.was_sent = False
            log.save(update_fields=['was_sent'])
            raise RuntimeError('Failed to send verification email. Please check your email settings or try again later.')
        print(f"[OTP] email={email} code={code}", flush=True)
    elif settings.DEBUG and settings.OTP_PROVIDER=='console': print(f'[MLIMI HUB DEV OTP] {phone}: {code}')
    else: raise RuntimeError('OTP provider is not configured. Contact the system administrator.')
    log.was_sent=True; log.save(update_fields=['was_sent']); return code

def verify_otp(phone,purpose,code):
    digest=hashlib.sha256(code.encode()).hexdigest(); item=OtpCode.objects.filter(phone_number=phone,purpose=purpose,code_hash=digest,used_at__isnull=True,expires_at__gt=timezone.now()).first()
    if not item: return False
    item.used_at=timezone.now(); item.save(update_fields=['used_at']); return True
