from django.urls import path
from .views import register,verify,PhoneLoginView,logout_view,set_language,profile_view,edit_profile
app_name='accounts'
urlpatterns=[path('register/',register,name='register'),path('verify/',verify,name='verify'),path('login/',PhoneLoginView.as_view(),name='login'),path('logout/',logout_view,name='logout'),path('language/',set_language,name='language'),path('profile/',profile_view,name='profile'),path('profile/edit/',edit_profile,name='edit_profile')]