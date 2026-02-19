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
    Serializer for triggering emotion analysis via text, image (video frame), or audio.
    """
    text = serializers.CharField(required=False, allow_blank=True)
    image = serializers.CharField(required=False, help_text="Base64 encoded image frame")
    audio = serializers.FileField(required=False, help_text="Audio file")
    video = serializers.FileField(required=False, help_text="Video file")
    source_type = serializers.ChoiceField(
        choices=[('chat', 'Chat'), ('journal', 'Journal'), ('video', 'Video'), ('audio', 'Audio'), ('photo', 'Photo')],
        default='chat'
    )
