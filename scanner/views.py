from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.translation import get_language
from datetime import timedelta
from subscriptions.decorators import require_feature
from .forms import ScanForm, ExpertRequestForm
from .models import ScanResult
from .services import analyse_upload


def _device_coordinates(request):
    """Coordinates posted by the browser's device geolocation (hidden
    inputs filled only after the farmer taps 'Use my location').
    There is no manual location field anywhere in the UI. Invalid or
    partial values are ignored, so location stays optional."""
    try:
        latitude = float(request.POST.get('latitude') or '')
        longitude = float(request.POST.get('longitude') or '')
    except (TypeError, ValueError):
        return None, None, None
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None, None, None
    try:
        accuracy = float(request.POST.get('location_accuracy_m') or '')
        accuracy = accuracy if accuracy >= 0 else None
    except (TypeError, ValueError):
        accuracy = None
    return latitude, longitude, accuracy

@login_required
@require_feature('scanner')
def scan(request):
    form = ScanForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        # Analyse in the language the farmer is currently seeing; the saved
        # preference (kept in sync by the language switcher) is the fallback.
        active_language = (get_language() or '')[:2]
        obj.language_used = active_language if active_language in ('en', 'ny') else request.user.preferred_language
        obj.progress_parent_id = request.session.pop('progress_parent', None)
        obj.latitude, obj.longitude, obj.location_accuracy_m = _device_coordinates(request)
        obj.save()
        result = analyse_upload(obj.image.path, obj.category, obj.subject_name)

        # Enforce trial and rolling 30-day package scan allowances. Unable-to-determine results do not consume a scan.
        from subscriptions.decorators import current_subscription
        sub = current_subscription(request.user)
        if sub:
            recent = ScanResult.objects.filter(user=request.user, created_at__gte=max(sub.start_date, timezone.now() - timedelta(days=30))).exclude(status='unable_to_determine').count()
            limit = 3 if sub.status == 'trial' else sub.package.monthly_scan_allowance
            if recent >= limit:
                obj.delete()
                messages.error(request, 'Your included scan allowance has been used. Please renew or purchase an available top-up.')
                return redirect('scanner:scan')

        # SAFE version - uses .get() so it NEVER crashes with KeyError
        obj.status = result.get('status', 'unable_to_determine')
        label = result.get('label', 'Unable to determine')
        obj.predicted_label = label[:150] if label else 'Unable to determine'
        obj.confidence = result.get('confidence', 0.0)
        obj.model_version = result.get('model_version', 'gemini-1.5-flash')
        obj.guidance_text = result.get('guidance', result.get('advice', result.get('recommendation', '')))
        obj.save()
        messages.warning(request, 'Screening is advisory. No automatic medicine or pesticide dosage is provided.')
        return redirect('scanner:detail', pk=obj.pk)
    return render(request, 'scanner/scan.html', {'form': form, 'history': ScanResult.objects.filter(user=request.user)[:10]})

@login_required
def detail(request, pk):
    item = get_object_or_404(ScanResult, pk=pk, user=request.user)
    return render(request, 'scanner/detail.html', {'item': item})

@login_required
def ask_expert(request, pk):
    item = get_object_or_404(ScanResult, pk=pk, user=request.user)
    form = ExpertRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.scan = item
        obj.user = request.user
        obj.save()
        messages.success(request, 'Your question has been sent for expert review.')
        return redirect('scanner:detail', pk=pk)
    return render(request, 'scanner/expert.html', {'form': form, 'item': item})

@login_required
@require_feature('scanner')
def progress_scan(request, pk):
    parent = get_object_or_404(ScanResult, pk=pk, user=request.user)
    if (timezone.now() - parent.created_at) < timedelta(days=5):
        messages.info(request, 'For a useful progress comparison, re-scan after approximately 7 days.')
    request.session['progress_parent'] = parent.pk
    return redirect('scanner:scan')