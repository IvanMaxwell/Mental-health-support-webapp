"""
apps/chat/views.py

The chat endpoint is where Gemini + EmoSense + crisis handling all meet.

Flow for POST /api/chat/send/:
  1. Receive user message
  2. (Optional) call EmoSense /analyze/text for emotion + tone + crisis flag
  3. Pass tone hint to Gemini → generate response
  4. Run crisis handler (appends resources if crisis=True)
  5. Persist both messages with emotion data
  6. Return to frontend
"""

import asyncio
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import ChatSession, ChatMessage
from .serializers import (
    ChatSessionSerializer,
    ChatSessionListSerializer,
    SendMessageSerializer,
)
from services.gemini_service import generate_response
from services.emosense_client import emosense
from services.crisis_handler import check_and_handle_crisis


class ChatSessionListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ChatSessionSerializer
        return ChatSessionListSerializer

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ChatSessionDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user)


class SendMessageView(APIView):
    """
    POST /api/chat/send/
    Body: { message, session_id (optional), analyze_emotion (bool) }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        message_text = data["message"]
        analyze = data["analyze_emotion"]

        # ── 1. Get or create chat session ─────────────────────────────────────
        session_id = data.get("session_id")
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=user)
            except ChatSession.DoesNotExist:
                return Response({"error": "Session not found."}, status=404)
        else:
            session = ChatSession.objects.create(user=user)

        # ── 2. Load conversation history ──────────────────────────────────────
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in session.messages.order_by("created_at")
        ]

        # ── 3. Emotion analysis (sync call — EmoSense is fast at ~60ms) ───────
        emotion_result = {}
        tone = "neutral"
        crisis_flagged = False

        if analyze:
            context_texts = [m["content"] for m in history[-4:] if m["role"] == "user"]
            emotion_result = emosense.sync_analyze_text(
                text=message_text,
                context=context_texts,
                top_k=8,
            )
            tone = emotion_result.get("tone", "neutral")

        # ── 4. Generate Gemini response ───────────────────────────────────────
        gemini_reply = generate_response(message_text, history, tone=tone)

        # ── 5. Crisis check ───────────────────────────────────────────────────
        final_reply, crisis_flagged = check_and_handle_crisis(
            user_id=user.id,
            emosense_result=emotion_result,
            gemini_response=gemini_reply,
        )

        # ── 6. Persist messages ───────────────────────────────────────────────
        ChatMessage.objects.create(
            session=session,
            role="user",
            content=message_text,
            emotion_analysis=emotion_result if emotion_result else None,
            crisis_flagged=crisis_flagged,
        )
        ChatMessage.objects.create(
            session=session,
            role="assistant",
            content=final_reply,
        )

        # Update session title from first message
        if session.messages.count() == 2:
            session.title = message_text[:60]
            session.save(update_fields=["title", "updated_at"])

        return Response({
            "response": final_reply,
            "session_id": session.id,
            "emotion": emotion_result if emotion_result else None,
            "crisis_flagged": crisis_flagged,
        })
