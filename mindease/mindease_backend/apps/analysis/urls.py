from django.urls import path
from .views import (
    AnalyzeTextView, AnalyzeAudioView, AnalyzeVideoView,
    AnalyzeMultimodalView, AnalysisGraphView,
    AnalysisCalendarView, AnalysisHistoryView,
)

urlpatterns = [
    # Input modality endpoints
    path("text/",        AnalyzeTextView.as_view(),       name="analyze-text"),
    path("audio/",       AnalyzeAudioView.as_view(),      name="analyze-audio"),
    path("video/",       AnalyzeVideoView.as_view(),      name="analyze-video"),
    path("multimodal/",  AnalyzeMultimodalView.as_view(), name="analyze-multimodal"),

    # Frontend display endpoints (analysis page tabs)
    path("graph/",       AnalysisGraphView.as_view(),     name="analysis-graph"),
    path("calendar/",    AnalysisCalendarView.as_view(),  name="analysis-calendar"),
    path("history/",     AnalysisHistoryView.as_view(),   name="analysis-history"),
]
