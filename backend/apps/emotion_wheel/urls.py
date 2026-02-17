"""
Emotion wheel URLs.
"""
from django.urls import path
from .views import EmotionWheelEntryListCreateView, EmotionWheelEntryDetailView

urlpatterns = [
    path('', EmotionWheelEntryListCreateView.as_view(), name='emotion-wheel-list'),
    path('<uuid:pk>/', EmotionWheelEntryDetailView.as_view(), name='emotion-wheel-detail'),
]
