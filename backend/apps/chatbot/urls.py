"""
URL configuration for chatbot app.
"""
from django.urls import path
from .views import ChatSendView, ChatHistoryView, ChatFeedbackView

urlpatterns = [
    path('send/', ChatSendView.as_view(), name='chat-send'),
    path('history/', ChatHistoryView.as_view(), name='chat-history'),
    path('feedback/', ChatFeedbackView.as_view(), name='chat-feedback'),
]
