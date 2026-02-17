"""
URL configuration for journal app.
"""
from django.urls import path
from .views import JournalListCreateView, JournalDetailView

urlpatterns = [
    path('', JournalListCreateView.as_view(), name='journal-list-create'),
    path('<uuid:pk>/', JournalDetailView.as_view(), name='journal-detail'),
]
