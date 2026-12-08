from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('accounts.urls')),
    path('industries/', include('industries.urls')),
    path('departments/', include('departments.urls')),
    path('approvals/', include('approvals.urls')),
    path('inspections/', include('inspections.urls')),
    path('compliance/', include('compliance.urls')),
    path('schemes/', include('schemes.urls')),
    path('grievances/', include('grievances.urls')),
    path('notifications/', include('notifications.urls')),
    path('analytics/', include('analytics.urls')),
    path('audit/', include('audit.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
