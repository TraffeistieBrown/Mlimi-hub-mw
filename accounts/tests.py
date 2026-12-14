from datetime import date,timedelta
import io, tempfile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase,override_settings
from django.urls import reverse
from django.utils import timezone
from .forms import RegisterForm
from .models import User,OtpRequestLog,UserProfile
from .services import issue_otp,OtpLimitError
class RegistrationRulesTests(TestCase):
 def test_password_policy(self):
  f=RegisterForm(data={'full_name':'Test Farmer','phone_number':'+265991234567','email':'','date_of_birth':date(1990,1,1),'preferred_language':'en','otp_channel_preference':'sms','password':'FarmStrong123!','confirm_password':'FarmStrong123!'})
  self.assertTrue(f.is_valid(),f.errors)
 def test_underage_rejected(self):
  f=RegisterForm(data={'full_name':'Test Farmer','phone_number':'+265991234568','email':'','date_of_birth':date.today()-timedelta(days=365*16),'preferred_language':'en','otp_channel_preference':'sms','password':'FarmStrong123!','confirm_password':'FarmStrong123!'})
  self.assertFalse(f.is_valid())
 @override_settings(DEBUG=True,OTP_PROVIDER='console')
 def test_otp_limit_ten(self):
  phone='+265991234569'
  for _ in range(10): issue_otp(phone,'sms','register')
  with self.assertRaises(OtpLimitError): issue_otp(phone,'sms','register')
def _png_upload(name='avatar.png'):
 from PIL import Image
 buffer=io.BytesIO(); Image.new('RGB',(8,8),(20,120,40)).save(buffer,format='PNG')
 return SimpleUploadedFile(name,buffer.getvalue(),content_type='image/png')
@override_settings(MEDIA_ROOT=tempfile.mkdtemp(prefix='mlimi-profile-media-'))
class ProfileTests(TestCase):
 def setUp(self):
  self.user=User.objects.create_user(phone_number='+265996666666',password='FarmStrong123!',full_name='Navcheck Farmer')
  from subscriptions.models import PackageDefinition,Subscription
  package,_=PackageDefinition.objects.get_or_create(code='COMPLETE',defaults={'name':'Mlimi Complete','monthly_scan_allowance':30})
  if 'Mlimi Complete' not in PackageDefinition.objects.values_list('name',flat=True): package.name='Mlimi Complete'; package.save()
  Subscription.objects.create(user=self.user,package=package,status='active',duration='monthly',start_date=timezone.now()-timedelta(days=1),end_date=timezone.now()+timedelta(days=30))
  self.client.force_login(self.user)
 def edit_data(self,**extra):
  data={'full_name':'Updated Farmer','email':'farmer@example.com','date_of_birth':'1990-05-01','preferred_language':'ny','district':'Lilongwe','traditional_authority':'Chitukula','village':'Nkhoma','farm_name':'Green Acres','farm_size_hectares':'2.50','main_crops':[],'main_livestock':[],'location_lat':'','location_lng':''}
  data.update(extra); return data
 def test_profile_page_shows_personal_info_and_package(self):
  response=self.client.get(reverse('accounts:profile'))
  self.assertContains(response,'Navcheck Farmer')
  self.assertContains(response,'Mlimi Complete')
  self.assertContains(response,'My package')
  self.assertContains(response,'Edit profile')
 def test_edit_profile_updates_information_and_location(self):
  response=self.client.post(reverse('accounts:edit_profile'),self.edit_data(location_lat='-13.962600',location_lng='33.774200'))
  self.assertRedirects(response,reverse('accounts:profile'))
  self.user.refresh_from_db(); profile=self.user.profile
  self.assertEqual(self.user.full_name,'Updated Farmer')
  self.assertEqual(profile.district,'Lilongwe'); self.assertEqual(profile.village,'Nkhoma')
  self.assertEqual(profile.farm_name,'Green Acres')
  self.assertEqual(float(profile.location_lat),-13.9626)
  self.assertEqual(self.client.cookies['django_language'].value,'ny')
 def test_edit_profile_accepts_profile_picture(self):
  response=self.client.post(reverse('accounts:edit_profile'),self.edit_data(photo=_png_upload()))
  self.assertRedirects(response,reverse('accounts:profile'))
  self.user.refresh_from_db()
  self.assertTrue(self.user.photo.name.startswith('profiles/'))
  response=self.client.get(reverse('core:home'))
  navbar=response.content.split(b'</nav>')[0]
  self.assertIn(b'profile-avatar',navbar)
 def test_partial_device_location_is_rejected(self):
  response=self.client.post(reverse('accounts:edit_profile'),self.edit_data(location_lat='-13.9626',location_lng=''))
  self.assertEqual(response.status_code,200)
  self.assertIsNone(UserProfile.objects.get(user=self.user).location_lat)
 def test_navbar_has_profile_icon_without_user_name_or_package(self):
  response=self.client.get(reverse('core:home'))
  navbar=response.content.split(b'</nav>')[0].decode()
  self.assertNotIn('Navcheck Farmer',navbar)
  self.assertNotIn('Mlimi Complete',navbar)
  self.assertIn(reverse('accounts:profile'),navbar)
  self.assertIn('bi-person-circle',navbar)
 def test_profile_requires_login(self):
  self.client.logout()
  self.assertEqual(self.client.get(reverse('accounts:profile')).status_code,302)
 def test_profile_and_edit_pages_are_professionally_arranged(self):
  response=self.client.get(reverse('accounts:profile'))
  self.assertContains(response,'profile-cover'); self.assertContains(response,'info-card'); self.assertContains(response,'package-card')
  response=self.client.get(reverse('accounts:edit_profile'))
  self.assertContains(response,'profile-cover'); self.assertContains(response,'sticky-save-bar'); self.assertContains(response,'Save profile')
  self.assertContains(response,'id="profile-photo-input"')
 def test_login_and_register_pages_are_professional(self):
  self.client.logout()
  response=self.client.get(reverse('accounts:login'))
  self.assertContains(response,'auth-brand-icon'); self.assertContains(response,'Welcome back'); self.assertContains(response,'auth-side-panel'); self.assertContains(response,'auth-shell-card')
  response=self.client.get(reverse('accounts:register'))
  self.assertContains(response,'auth-brand-icon'); self.assertContains(response,'Join Mlimi Hub'); self.assertContains(response,'password-bar')
 def test_logout_is_a_confirmation_page_then_signs_out(self):
  response=self.client.get(reverse('accounts:logout'))
  self.assertContains(response,'Sign out of Mlimi Hub?'); self.assertContains(response,'Stay logged in')
  self.assertContains(response,'Navcheck Farmer'); self.assertContains(response,'Mlimi Complete'); self.assertContains(response,'Signed in as')
  response=self.client.post(reverse('accounts:logout'))
  self.assertRedirects(response,reverse('core:home'))
  self.assertEqual(self.client.get(reverse('accounts:profile')).status_code,302)
 def test_verify_page_renders_professionally(self):
  pending=User.objects.create_user(phone_number='+265997777777',password='FarmStrong123!',full_name='Pending Farmer')
  session=self.client.session; session['pending_user_id']=pending.pk; session.save()
  response=self.client.get(reverse('accounts:verify'))
  self.assertContains(response,'Verify your phone'); self.assertContains(response,'auth-brand-icon'); self.assertContains(response,'Back to register')
 def test_login_form_logs_user_in(self):
  self.client.logout()
  response=self.client.post(reverse('accounts:login'),{'username':'+265996666666','password':'FarmStrong123!'})
  self.assertRedirects(response,reverse('core:dashboard'),fetch_redirect_response=False)
