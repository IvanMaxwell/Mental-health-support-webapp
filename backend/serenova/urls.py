"""
Main URL configuration for SERENOVA.
Section 15: API Routing
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .utils import status_view, home_view

urlpatterns = [
    # Root
    path('', home_view, name='home'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/auth/', include('apps.users.urls')),
    path('api/chatbot/', include('apps.chatbot.urls')),
    path('api/journal/', include('apps.journal.urls')),
    path('api/mood/', include('apps.mood.urls')),
    path('api/emotion/', include('apps.emotion_detection.urls')),
    path('api/emotion-wheel/', include('apps.emotion_wheel.urls')),
    path('api/activity/', include('apps.activity.urls')),
    path('api/dashboard/', include('apps.dashboard.urls')),
    path('api/graph/', include('apps.graph.urls')),
    path('api/status/', status_view, name='api-status'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
