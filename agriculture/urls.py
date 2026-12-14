from django.urls import path
from . import views
app_name='agriculture'
urlpatterns=[
 path('records/',views.records,name='records'),
 path('records/add/<str:kind>/',views.add_record,name='add_record'),
 path('records/<str:kind>/<int:pk>/edit/',views.edit_record,name='edit_record'),
 path('records/download/csv/',views.download_records_csv,name='download_records_csv'),
 path('records/download/pdf/',views.download_records_pdf,name='download_records_pdf'),
 path('weather/',views.weather,name='weather'),
 path('crop-calendar/',views.crop_calendar,name='crop_calendar'),
 path('catalogue/',views.catalogue,name='catalogue'),
]
