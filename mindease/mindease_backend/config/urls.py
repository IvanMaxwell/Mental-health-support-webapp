from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # ── Auth ──────────────────────────────────────────────────────────────────
    path("api/auth/", include("apps.accounts.urls")),

    # ── Core Apps ─────────────────────────────────────────────────────────────
    path("api/mood/",       include("apps.mood.urls")),
    path("api/journal/",    include("apps.journal.urls")),
    path("api/chat/",       include("apps.chat.urls")),
    path("api/analysis/",   include("apps.analysis.urls")),
    path("api/media/",      include("apps.media_vault.urls")),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    try:
        import debug_toolbar
        urlpatterns = [
            path("__debug__/", include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass
