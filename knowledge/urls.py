from django.urls import path
from .views import library
app_name='knowledge'
urlpatterns=[path('',library,name='library')]
