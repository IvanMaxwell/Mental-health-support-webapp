"""
Mood tracking models.
Section 2.2.3: Mood Log Model
Section 7: Mood Tracker
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class MoodLog(models.Model):
    """
    Daily mood entries with 5-emoji scale.
    Section 7.1: Emoji scale 1-5
    """
    MOOD_CHOICES = [
        (1, 'Very Bad'),
        (2, 'Bad'),
        (3, 'Neutral'),
        (4, 'Good'),
        (5, 'Very Good'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mood_logs')
    
    # Mood data
    mood_level = models.IntegerField(choices=MOOD_CHOICES)
    note = models.TextField(blank=True, help_text="Optional note about the mood")
    
    # Associated photo (Section 7.4)
    photo = models.ImageField(upload_to='mood_photos/', null=True, blank=True)
    photo_uuid = models.UUIDField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'mood_logs'
        ordering = ['-created_at']
        verbose_name = 'Mood Log'
        verbose_name_plural = 'Mood Logs'
        unique_together = [['user', 'created_at']]  # One mood per timestamp
    
    def __str__(self):
        return f"Mood {self.mood_level}/5 - {self.user.email} - {self.created_at.date()}"
