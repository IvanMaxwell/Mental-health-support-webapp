"""
Chatbot models for AI conversation history.
Section 2.2.4: Chat Message Model
Section 4: AI Chatbot
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class ChatMessage(models.Model):
    """
    Chat message history with emotion tracking.
    Section 4.1: Gemini-based chatbot
    """
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    EMOTION_CHOICES = [
        ('anger', 'Anger'),
        ('sadness', 'Sadness'),
        ('happiness', 'Happiness'),
        ('disgust', 'Disgust'),
        ('fear', 'Fear'),
        ('surprise', 'Surprise'),
        ('neutral', 'Neutral'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    
    # Message data
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    
    # Emotion detection (Section 5)
    detected_emotion = models.CharField(max_length=20, choices=EMOTION_CHOICES, null=True, blank=True)
    emotion_confidence = models.FloatField(null=True, blank=True)
    
    # Session tracking
    session_id = models.UUIDField(null=True, blank=True, db_index=True)
    
    # Feedback (Section 15: Rate response)
    feedback_rating = models.IntegerField(null=True, blank=True, help_text="1-5 stars")
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'
        indexes = [
            models.Index(fields=['user', 'session_id']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."
