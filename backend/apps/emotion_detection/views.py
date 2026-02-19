"""
Emotion detection views.
Section 5: AI Emotion Analysis API
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import EmotionDetection
from .serializers import EmotionDetectionSerializer, EmotionAnalyzeSerializer
from ai_engine.engine import AIEngine

ai_engine = AIEngine()


class EmotionAnalyzeView(APIView):
    """
    Analyze text for emotions using AI Engine.
    POST /api/emotion/analyze/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = EmotionAnalyzeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        text = serializer.validated_data.get('text')
        image = serializer.validated_data.get('image')
        audio_file = serializer.validated_data.get('audio')
        video_file = request.FILES.get('video') # Explicitly check for video
        source_type = serializer.validated_data['source_type']
        
        # Determine source text representation
        source_val = text or f"[{source_type.capitalize()} Analysis]"
        
        # Detect emotion
        audio_bytes = audio_file.read() if audio_file else None
        video_bytes = video_file.read() if video_file else None
        
        detected_emotion, confidence = ai_engine.detect_emotion(
            text=text, 
            image_base64=image,
            audio_bytes=audio_bytes,
            video_bytes=video_bytes
        )
        
        # Save detection result
        detection = EmotionDetection.objects.create(
            user=request.user,
            source_text=source_val,
            source_type=source_type,
            detected_emotion=detected_emotion,
            confidence_score=confidence
        )
        
        return Response({
            'success': True,
            'data': EmotionDetectionSerializer(detection).data
        })


class EmotionHistoryView(APIView):
    """
    Get historical emotion detections.
    GET /api/emotion/history/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        detections = EmotionDetection.objects.filter(user=request.user)
        serializer = EmotionDetectionSerializer(detections, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
