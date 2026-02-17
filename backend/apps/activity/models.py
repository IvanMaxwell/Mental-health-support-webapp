"""
Activity models for tracking user activities.
Section 10: Activity Tracking
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class Activity(models.Model):
    """
    User activity log.
    Section 10.1: Activity types (Physical, Mental, etc.)
    """
    CATEGORY_CHOICES = [
        ('physical', 'Physical Activity'),
        ('mental', 'Mental Wellness'),
        ('creative', 'Creative Expression'),
        ('social', 'Social Connection'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    
    # Activity details
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    duration_minutes = models.PositiveIntegerField(help_text="Duration in minutes")
    
    # Optional metrics
    calories_burned = models.PositiveIntegerField(null=True, blank=True)
    steps = models.PositiveIntegerField(null=True, blank=True)
    
    # Context
    notes = models.TextField(blank=True)
    mood_log = models.ForeignKey('mood.MoodLog', on_delete=models.SET_NULL, null=True, blank=True, related_name='associated_activities')
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'activities'
        ordering = ['-created_at']
        verbose_name = 'Activity'
        verbose_name_plural = 'Activities'
    
    def __str__(self):
        return f"{self.name} ({self.duration_minutes} min) - {self.user.email}"
