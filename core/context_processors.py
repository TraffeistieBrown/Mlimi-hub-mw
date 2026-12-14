from django.utils.translation import get_language
from subscriptions.decorators import current_subscription
def site_context(request):
 sub=current_subscription(request.user) if request.user.is_authenticated else None
 # Active language comes from LocaleMiddleware (django_language cookie set by
 # the language switcher, or the signed-in user's saved preference applied by
 # middleware), never from a stale per-user field, so the switcher always
 # reflects — and changes — the language actually being rendered.
 return {'current_subscription':sub,'site_language':(get_language() or 'en')[:2]}
