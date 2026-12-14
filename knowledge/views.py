from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q
from subscriptions.decorators import require_feature
from .models import KnowledgeLibraryEntry
@login_required
@require_feature('library')
def library(request):
 q=request.GET.get('q',''); entries=KnowledgeLibraryEntry.objects.all()
 if q: entries=entries.filter(Q(common_name__icontains=q)|Q(scientific_name__icontains=q)|Q(symptoms__icontains=q)|Q(subject_name__icontains=q))
 return render(request,'knowledge/library.html',{'entries':entries,'q':q})
