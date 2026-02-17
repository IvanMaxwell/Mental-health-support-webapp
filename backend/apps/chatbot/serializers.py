"""
Chatbot serializers.
Section 15: API Endpoints - Chatbot
"""
from rest_framework import serializers
from .models import ChatMessage


class ChatMessageSerializer(serializers.ModelSerializer):
    """Chat message serializer."""
    
    class Meta:
        model = ChatMessage
        fields = ['id', 'role', 'content', 'detected_emotion', 'emotion_confidence',
                  'session_id', 'feedback_rating', 'created_at']
        read_only_fields = ['id', 'detected_emotion', 'emotion_confidence', 'created_at']


class ChatSendSerializer(serializers.Serializer):
    """
    Send chat message serializer.
    POST /api/chatbot/send/
    """
    message = serializers.CharField()
    session_id = serializers.UUIDField(required=False, allow_null=True)
