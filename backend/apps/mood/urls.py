"""
URL configuration for mood app.
"""
from django.urls import path
from .views import MoodLogListCreateView, MoodLogDetailView

urlpatterns = [
    path('', MoodLogListCreateView.as_view(), name='mood-list-create'),
    path('<uuid:pk>/', MoodLogDetailView.as_view(), name='mood-detail'),
]
