"""
Chatbot views with AI integration.
Section 4: AI Chatbot & Section 15: API Endpoints
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import generics
from django.db.models import Q
from .models import ChatMessage
from .serializers import ChatMessageSerializer, ChatSendSerializer
from ai_engine.engine import AIEngine
import uuid
import logging

logger = logging.getLogger(__name__)

# Initialize AI Engine
ai_engine = AIEngine()


class ChatSendView(APIView):
    """
    Send message to AI chatbot.
    POST /api/chatbot/send/
    Section 4.2: Gemini Integration
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChatSendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user_message = serializer.validated_data['message']
        session_id = serializer.validated_data.get('session_id') or uuid.uuid4()
        
        # Multimodal Inputs
        image_b64 = request.data.get('image') # base64
        audio_file = request.FILES.get('audio')
        video_file = request.FILES.get('video')
        
        audio_bytes = audio_file.read() if audio_file else None
        video_bytes = video_file.read() if video_file else None

        # 1. Detect emotion first (prioritize multimodal if present)
        detected_emotion, confidence = ai_engine.detect_emotion(
            text=user_message,
            image_base64=image_b64,
            audio_bytes=audio_bytes,
            video_bytes=video_bytes
        )
        
        # 2. Get history
        history = list(
            ChatMessage.objects.filter(
                user=request.user,
                session_id=session_id
            ).order_by('created_at').values('role', 'content')[:10]
        )
        
        # 3. Generate response through Enterprise Pipeline
        engine_result = ai_engine.generate_response(
            user_id=request.user.id,
            user_message=user_message,
            detected_emotion=detected_emotion,
            session_id=str(session_id),
            conversation_history=history,
            image_base64=image_b64,
            audio_bytes=audio_bytes,
            video_bytes=video_bytes
        )
        
        ai_response = engine_result['response']
        is_crisis = engine_result.get('crisis', False)
        persona_used = engine_result.get('persona', 'unknown')
        
        # 4. Save messages
        ChatMessage.objects.create(
            user=request.user,
            role='user',
            content=user_message,
            detected_emotion=detected_emotion,
            session_id=session_id
        )
        
        assistant_chat = ChatMessage.objects.create(
            user=request.user,
            role='assistant',
            content=ai_response,
            session_id=session_id
        )
        
        return Response({
            'success': True,
            'data': {
                'response': ai_response,
                'detected_emotion': detected_emotion,
                'emotion_confidence': confidence,
                'persona': persona_used,
                'crisis_detected': is_crisis,
                'insights': engine_result.get('insights', {}),
                'latency': engine_result.get('latency'),
                'session_id': str(session_id),
                'message_id': str(assistant_chat.id)
            }
        })


class ChatHistoryView(generics.ListAPIView):
    """
    Get chat history.
    GET /api/chatbot/history/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ChatMessageSerializer
    
    def get_queryset(self):
        session_id = self.request.query_params.get('session_id')
        queryset = ChatMessage.objects.filter(user=self.request.user)
        
        if session_id:
            queryset = queryset.filter(session_id=session_id)
        
        return queryset.order_by('created_at')


class ChatFeedbackView(APIView):
    """
    Rate chatbot response.
    POST /api/chatbot/feedback/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        message_id = request.data.get('message_id')
        rating = request.data.get('rating')
        
        if not message_id or rating is None:
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'message_id and rating are required'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            message = ChatMessage.objects.get(
                id=message_id,
                user=request.user,
                role='assistant'
            )
            message.feedback_rating = rating
            message.save()
            
            return Response({
                'success': True,
                'data': {'message': 'Feedback recorded'}
            })
        except ChatMessage.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'MESSAGE_NOT_FOUND',
                    'message': 'Message not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
