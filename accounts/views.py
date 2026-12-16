from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.shortcuts import render,redirect
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext as _
from .forms import RegisterForm,LoginForm,UserProfileEditForm,FarmProfileForm
from .models import User,UserProfile,AuditLog
from .services import issue_otp,verify_otp,OtpLimitError
class PhoneLoginView(LoginView): template_name='accounts/login.html'; authentication_form=LoginForm

def register(request):
    if request.method=='POST':
        form=RegisterForm(request.POST)
        if form.is_valid():
            user=form.save(commit=False); user.set_password(form.cleaned_data['password']); user.is_active=False; user.save(); UserProfile.objects.create(user=user)
            request.session['pending_user_id']=user.pk
            try: issue_otp(user.phone_number,user.otp_channel_preference,'register',request.META.get('REMOTE_ADDR'),user.email)
            except OtpLimitError as e: messages.error(request,str(e)); user.delete(); return render(request,'accounts/register.html',{'form':form})
            except RuntimeError as e: messages.error(request,str(e)); user.delete(); return render(request,'accounts/register.html',{'form':form})
            messages.success(request,'Verification code sent. In development, check the server console for SMS/WhatsApp test codes.')
            return redirect('accounts:verify')
    else: form=RegisterForm()
    return render(request,'accounts/register.html',{'form':form})
def verify(request):
    uid=request.session.get('pending_user_id')
    user=User.objects.filter(pk=uid).first()
    if not user: return redirect('accounts:register')
    if request.method=='POST' and verify_otp(user.phone_number,'register',request.POST.get('code','')):
        user.is_active=True; user.phone_verified_at=timezone.now(); user.save(update_fields=['is_active','phone_verified_at']); login(request,user,backend='accounts.backends.PhoneOrEmailBackend'); request.session.pop('pending_user_id',None); messages.success(request,'Phone verified. Welcome to Mlimi Hub.'); return redirect('subscriptions:trial_or_plans')
    if request.method=='POST': messages.error(request,'The code is invalid or has expired.')
    return render(request,'accounts/verify.html',{'user':user})
def logout_view(request):
    if request.method=='POST':
        logout(request); return redirect('core:home')
    return render(request,'accounts/logout.html')
@require_POST
def set_language(request):
    lang=request.POST.get('language','en')
    if lang not in ['en','ny']: lang='en'
    # Keep the saved preference in step with the switcher so server-side
    # features that read preferred_language (e.g. scanner language) match
    # the language the farmer is actually seeing.
    if request.user.is_authenticated: request.user.preferred_language=lang; request.user.save(update_fields=['preferred_language'])
    request.session['language']=lang
    next_url=request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(next_url,allowed_hosts={request.get_host()},require_https=request.is_secure()):
        next_url='/'
    response=redirect(next_url)
    from django.conf import settings as dj_settings
    response.set_cookie(
        dj_settings.LANGUAGE_COOKIE_NAME,
        lang,
        max_age=365*24*60*60,
        path=dj_settings.LANGUAGE_COOKIE_PATH,
        domain=dj_settings.LANGUAGE_COOKIE_DOMAIN,
        secure=dj_settings.LANGUAGE_COOKIE_SECURE,
        httponly=dj_settings.LANGUAGE_COOKIE_HTTPONLY,
        samesite=dj_settings.LANGUAGE_COOKIE_SAMESITE
    )
    return response
@login_required
def profile_view(request):
    from subscriptions.decorators import current_subscription
    from scanner.models import ScanResult
    profile_obj,_created=UserProfile.objects.get_or_create(user=request.user)
    subscription=current_subscription(request.user)
    return render(request,'accounts/profile.html',{
        'profile_obj':profile_obj,
        'subscription':subscription,
        'days_remaining':(subscription.end_date-timezone.now()).days if subscription else None,
        'crop_count':request.user.crop_records.count(),
        'animal_count':request.user.livestock_records.count(),
        'listing_count':request.user.listings.count(),
        'scan_count':ScanResult.objects.filter(user=request.user).count(),
    })
@login_required
def edit_profile(request):
    profile_obj,_created=UserProfile.objects.get_or_create(user=request.user)
    user_form=UserProfileEditForm(request.POST or None,request.FILES or None,instance=request.user)
    farm_form=FarmProfileForm(request.POST or None,request.FILES or None,instance=profile_obj)
    if request.method=='POST' and user_form.is_valid() and farm_form.is_valid():
        user_form.save(); farm_form.save()
        messages.success(request,_('Profile updated.'))
        response=redirect('accounts:profile')
        # Apply the saved language preference straight away.
        lang=request.user.preferred_language
        request.session['language']=lang
        from django.conf import settings as dj_settings
        response.set_cookie(
            dj_settings.LANGUAGE_COOKIE_NAME,
            lang,
            max_age=365*24*60*60,
            path=dj_settings.LANGUAGE_COOKIE_PATH,
            domain=dj_settings.LANGUAGE_COOKIE_DOMAIN,
            secure=dj_settings.LANGUAGE_COOKIE_SECURE,
            httponly=dj_settings.LANGUAGE_COOKIE_HTTPONLY,
            samesite=dj_settings.LANGUAGE_COOKIE_SAMESITE
        )
        return response
    return render(request,'accounts/edit_profile.html',{'user_form':user_form,'farm_form':farm_form,'profile_obj':profile_obj})
