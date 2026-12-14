from django import forms
from .models import CropRecord,LivestockRecord,ExpenseIncome,DiaryNote,HarvestStock,DiseaseEvent
class CropRecordForm(forms.ModelForm):
 class Meta: model=CropRecord; exclude=('user',); widgets={'planting_date':forms.DateInput(attrs={'type':'date'}),'expected_harvest':forms.DateInput(attrs={'type':'date'}),'actual_harvest':forms.DateInput(attrs={'type':'date'})}
class LivestockRecordForm(forms.ModelForm):
 class Meta: model=LivestockRecord; exclude=('user',); widgets={'acquisition_date':forms.DateInput(attrs={'type':'date'})}
class ExpenseIncomeForm(forms.ModelForm):
 class Meta: model=ExpenseIncome; exclude=('user',); widgets={'transaction_date':forms.DateInput(attrs={'type':'date'})}
class DiaryNoteForm(forms.ModelForm):
 class Meta: model=DiaryNote; exclude=('user',)
class HarvestStockForm(forms.ModelForm):
 class Meta: model=HarvestStock; exclude=('user',)
class DiseaseEventForm(forms.ModelForm):
 class Meta: model=DiseaseEvent; exclude=('user','scan'); widgets={'event_date':forms.DateInput(attrs={'type':'date'})}
