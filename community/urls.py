from django.urls import path
from . import views
app_name='community'
urlpatterns=[path('',views.feed,name='feed'),path('new/',views.create,name='create')]
