from django.urls import path
from .views import MoodEntryListCreateView, MoodEntryDetailView, MoodGraphView

urlpatterns = [
    path("entries/",        MoodEntryListCreateView.as_view(), name="mood-list"),
    path("entries/<int:pk>/", MoodEntryDetailView.as_view(),  name="mood-detail"),
    path("graph/",          MoodGraphView.as_view(),          name="mood-graph"),
]
