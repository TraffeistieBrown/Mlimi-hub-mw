from django.urls import path
from . import views
app_name='marketplace'
urlpatterns=[path('',views.listing_list,name='list'),path('new/',views.create,name='create'),path('<int:pk>/',views.detail,name='detail'),path('<int:pk>/sold/',views.mark_sold,name='sold')]
