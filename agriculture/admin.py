from django.contrib import admin
from .models import *
admin.site.register([Crop,AnimalSpecies,CropRecord,LivestockRecord,ExpenseIncome,HarvestStock,DiseaseEvent,DiaryNote,CropCalendarEntry])
