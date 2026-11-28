"""
Root URL configuration for Polar Science Portal.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

urlpatterns = [
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('repository/', include('repository.urls')),
    path('explore/', include('outreach.urls')),
    path('media-archive/', include('media_gallery.urls')),
    path('news/', include('news.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
