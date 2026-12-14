from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('farm/', include('agriculture.urls')),
    path('scanner/', include('scanner.urls')),
    path('marketplace/', include('marketplace.urls')),
    path('community/', include('community.urls')),
    path('plans/', include('subscriptions.urls')),
    path('library/', include('knowledge.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)