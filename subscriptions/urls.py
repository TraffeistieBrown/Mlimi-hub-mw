from django.urls import path
from . import views
app_name='subscriptions'
urlpatterns=[path('',views.plans,name='plans'),path('start/',views.trial_or_plans,name='trial_or_plans'),path('subscribe/<int:price_id>/',views.subscribe,name='subscribe')]
