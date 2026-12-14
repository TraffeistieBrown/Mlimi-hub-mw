from django.urls import path
from . import views
app_name='scanner'
urlpatterns=[path('',views.scan,name='scan'),path('<int:pk>/',views.detail,name='detail'),path('<int:pk>/ask-expert/',views.ask_expert,name='ask_expert'),path('<int:pk>/progress/',views.progress_scan,name='progress')]
