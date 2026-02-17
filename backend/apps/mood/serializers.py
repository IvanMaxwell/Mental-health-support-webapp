"""
Mood tracking serializers.
Section 7: Mood Tracker
"""
from rest_framework import serializers
from .models import MoodLog


class MoodLogSerializer(serializers.ModelSerializer):
    """Mood log serializer with photo support."""
    
    class Meta:
        model = MoodLog
        fields = ['id', 'mood_level', 'note', 'photo', 'photo_uuid',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'photo_uuid', 'created_at', 'updated_at']
