"""
Emotion detection serializers.
Section 5: Emotion Detection
"""
from rest_framework import serializers
from .models import EmotionDetection


class EmotionDetectionSerializer(serializers.ModelSerializer):
    """Emotion detection results serializer."""
    
    class Meta:
        model = EmotionDetection
        fields = ['id', 'source_text', 'source_type', 'detected_emotion', 
                  'confidence_score', 'engine_version', 'created_at']
        read_only_fields = ['id', 'detected_emotion', 'confidence_score', 
                            'engine_version', 'created_at']


class EmotionAnalyzeSerializer(serializers.Serializer):
    """
    Serializer for triggering emotion analysis.
    """
    text = serializers.CharField()
    source_type = serializers.ChoiceField(choices=[('chat', 'Chat'), ('journal', 'Journal')], default='chat')
