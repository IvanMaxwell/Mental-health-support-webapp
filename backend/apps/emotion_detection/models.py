"""
Emotion detection models.
Section 5: AI-Powered Emotion Detection
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class EmotionDetection(models.Model):
    """
    Stores historical emotion detection results.
    Can be triggered by journal entries or chat messages.
    """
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='emotion_detections')
    
    # Source data
    source_text = models.TextField(help_text="The text analyzed")
    source_type = models.CharField(
        max_length=20, 
        choices=[('chat', 'Chat'), ('journal', 'Journal'), ('video', 'Video'), ('audio', 'Audio')], 
        default='chat'
    )
    
    # Detection results
    detected_emotion = models.CharField(max_length=20, choices=EMOTION_CHOICES)
    confidence_score = models.FloatField(default=0.0)
    
    # AI Engine Info
    engine_version = models.CharField(max_length=50, default='gemini-2.0-flash')
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'emotion_detections'
        ordering = ['-created_at']
        verbose_name = 'Emotion Detection'
        verbose_name_plural = 'Emotion Detections'

    def __str__(self):
        return f"{self.detected_emotion} ({self.confidence_score}) - {self.user.email}"
