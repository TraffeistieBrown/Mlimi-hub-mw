import re
from datetime import date
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import User, UserProfile
from django.utils.translation import gettext_lazy as _
class RegisterForm(forms.ModelForm):
    password=forms.CharField(widget=forms.PasswordInput(attrs={'id':'id_password','autocomplete':'new-password'}))
    confirm_password=forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model=User; fields=['full_name','phone_number','email','date_of_birth','preferred_language','otp_channel_preference']
        widgets={'date_of_birth':forms.DateInput(attrs={'type':'date'})}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['date_of_birth'].required=True
        self.fields['password'].widget.attrs.update({'minlength':8,'maxlength':64})
    def clean_date_of_birth(self):
        dob=self.cleaned_data['date_of_birth']
        if dob>date.today(): raise ValidationError('Date of birth cannot be in the future.')
        age=date.today().year-dob.year-((date.today().month,date.today().day)<(dob.month,dob.day))
        if age<18: raise ValidationError('You must be at least 18 years old to register.')
        return dob
    def clean_password(self):
        p=self.cleaned_data['password']
        if not 8<=len(p)<=64 or not re.search(r'[A-Za-z]',p) or not re.search(r'\d',p) or not re.search(r'[^A-Za-z0-9]',p): raise ValidationError('Password must be 8–64 characters and include a letter, number and symbol.')
        if p.lower() in {'password1!','qwerty123!','malawi123!','welcome123!'}: raise ValidationError('Choose a less common password.')
        return p
    def clean(self):
        data=super().clean()
        if data.get('password')!=data.get('confirm_password'): self.add_error('confirm_password','Passwords do not match.')
        if data.get('otp_channel_preference')=='email' and not data.get('email'): self.add_error('email','Email is required when Email OTP is selected.')
        return data
class LoginForm(AuthenticationForm):
    username=forms.CharField(label='Phone number or email')
class UserProfileEditForm(forms.ModelForm):
    class Meta:
        model=User; fields=['full_name','email','date_of_birth','preferred_language','photo']
        widgets={
            'full_name':forms.TextInput(attrs={'class':'form-control','placeholder':'Full name','id':'profile-full-name'}),
            'email':forms.EmailInput(attrs={'class':'form-control','placeholder':'Email (optional)'}),
            'date_of_birth':forms.DateInput(attrs={'type':'date','class':'form-control'}),
            'preferred_language':forms.Select(attrs={'class':'form-select'}),
            'photo':forms.ClearableFileInput(attrs={'class':'form-control','accept':'image/*','id':'profile-photo-input'}),
        }
class FarmProfileForm(forms.ModelForm):
    # Coordinates are hidden inputs filled only by the device-location
    # button (browser geolocation after an explicit tap) — never typed.
    class Meta:
        model=UserProfile; fields=['district','traditional_authority','village','farm_name','farm_size_hectares','main_crops','main_livestock','location_lat','location_lng']
        widgets={
            'district':forms.TextInput(attrs={'class':'form-control'}),
            'traditional_authority':forms.TextInput(attrs={'class':'form-control'}),
            'village':forms.TextInput(attrs={'class':'form-control'}),
            'farm_name':forms.TextInput(attrs={'class':'form-control'}),
            'farm_size_hectares':forms.NumberInput(attrs={'class':'form-control','step':'0.01','min':'0'}),
            'main_crops':forms.SelectMultiple(attrs={'class':'form-select','size':'5'}),
            'main_livestock':forms.SelectMultiple(attrs={'class':'form-select','size':'5'}),
            'location_lat':forms.HiddenInput(),'location_lng':forms.HiddenInput(),
        }
    def clean(self):
        data=super().clean()
        lat=data.get('location_lat'); lng=data.get('location_lng')
        if (lat is None) != (lng is None):
            self.add_error('location_lat',_('Device location must include both latitude and longitude, or neither. Tap “Use my location” or remove the location.'))
            return data
        if lat is not None and not (-90 <= float(lat) <= 90):
            self.add_error('location_lat',_('Invalid latitude from device location.'))
        if lng is not None and not (-180 <= float(lng) <= 180):
            self.add_error('location_lng',_('Invalid longitude from device location.'))
        return data
