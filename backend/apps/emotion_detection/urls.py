"""
Emotion detection URLs.
"""
from django.urls import path
from .views import EmotionAnalyzeView, EmotionHistoryView

urlpatterns = [
    path('analyze/', EmotionAnalyzeView.as_view(), name='emotion-analyze'),
    path('history/', EmotionHistoryView.as_view(), name='emotion-history'),
]
