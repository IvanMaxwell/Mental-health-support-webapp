"""
Photo dump models for memory collection.
Section 8: Photo Dump
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class PhotoDump(models.Model):
    """
    Photo storage model.
    Section 8.1: Upload disabled on Photo Dump page, upload via Mood Log page.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='photos')
    
    # Photo file (renamed to UUID on save - Section 8.1)
    photo = models.ImageField(upload_to='photo_dump/')
    caption = models.TextField(blank=True)
    
    # Associated mood log (if uploaded from mood tracker)
    mood_log = models.ForeignKey('mood.MoodLog', on_delete=models.SET_NULL, null=True, blank=True, related_name='attached_photos')
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'photo_dump'
        ordering = ['-created_at']
        verbose_name = 'Photo'
        verbose_name_plural = 'Photos'
    
    def __str__(self):
        return f"Photo {self.id} - {self.user.email}"
