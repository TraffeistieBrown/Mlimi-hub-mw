from django import forms
from .models import Listing
class ListingForm(forms.ModelForm):
 class Meta: model=Listing; exclude=('seller','status'); widgets={'description':forms.Textarea(attrs={'rows':4})}
