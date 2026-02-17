"""
Emotion Wheel models for granular emotion tracking.
Section 9: Emotion Wheel
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class EmotionWheelEntry(models.Model):
    """
    Granular emotion tracking based on Plutchik's Wheel of Emotions.
    Section 9.1: Primary, Secondary, Tertiary emotions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='emotion_wheel_entries')
    
    # Emotion Hierarchy
    primary_emotion = models.CharField(max_length=50, help_text="e.g., Joy, Sadness, Anger, Fear, Trust, Disgust, Surprise, Anticipation")
    secondary_emotion = models.CharField(max_length=50, blank=True, help_text="More specific variation e.g., Optimism")
    tertiary_emotion = models.CharField(max_length=50, blank=True, help_text="Very specific nuance e.g., Hopeful")
    
    # Intensity (1-10)
    intensity = models.IntegerField(default=5, help_text="Scale 1-10")
    
    # Context
    trigger = models.CharField(max_length=255, blank=True, help_text="What triggered this emotion?")
    notes = models.TextField(blank=True)
    
    # Link to generic MoodLog
    mood_log = models.ForeignKey('mood.MoodLog', on_delete=models.SET_NULL, null=True, blank=True, related_name='detailed_emotions')
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'emotion_wheel_entries'
        ordering = ['-created_at']
        verbose_name = 'Emotion Wheel Entry'
        verbose_name_plural = 'Emotion Wheel Entries'
    
    def __str__(self):
        return f"{self.primary_emotion} ({self.intensity}) - {self.user.email}"
