from rest_framework import serializers
from .models import ChatSession, ChatMessage


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ("id", "role", "content", "emotion_analysis", "crisis_flagged", "created_at")
        read_only_fields = ("id", "role", "emotion_analysis", "crisis_flagged", "created_at")


class ChatSessionSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)

    class Meta:
        model = ChatSession
        fields = ("id", "title", "messages", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class ChatSessionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for session list (no messages)."""
    class Meta:
        model = ChatSession
        fields = ("id", "title", "created_at", "updated_at")


class SendMessageSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=2000)
    session_id = serializers.IntegerField(required=False, allow_null=True)
    analyze_emotion = serializers.BooleanField(default=True)
