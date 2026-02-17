"""
Emotion wheel serializers.
Section 9: Emotion Wheel
"""
from rest_framework import serializers
from .models import EmotionWheelEntry


class EmotionWheelEntrySerializer(serializers.ModelSerializer):
    """Emotion wheel entry serializer."""
    
    class Meta:
        model = EmotionWheelEntry
        fields = ['id', 'primary_emotion', 'secondary_emotion', 'tertiary_emotion',
                  'intensity', 'trigger', 'notes', 'mood_log', 'created_at']
        read_only_fields = ['id', 'created_at']
