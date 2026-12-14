from django import forms
from django.utils.translation import gettext_lazy as _
from .models import ScanResult,ExpertRequest

ALLOWED_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.pdf', '.doc', '.docx', '.txt')
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class ScanForm(forms.ModelForm):
    class Meta: model=ScanResult; fields=['category','subject_name','image','consent_for_aggregate']

    def clean_image(self):
        upload = self.cleaned_data['image']
        name = (upload.name or '').lower()
        if not name.endswith(ALLOWED_EXTENSIONS):
            raise forms.ValidationError(_('Please add a photo (JPG, PNG or WebP) or a document (PDF, DOC, DOCX or TXT).'))
        if upload.size > MAX_UPLOAD_BYTES:
            raise forms.ValidationError(_('That file is larger than 10 MB. Please choose a smaller photo or document.'))
        return upload


class ExpertRequestForm(forms.ModelForm):
    class Meta: model=ExpertRequest; fields=['question']
