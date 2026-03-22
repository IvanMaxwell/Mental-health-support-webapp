"""
apps/analysis/views.py

Endpoints:
  POST /api/analysis/text/         → analyze text input
  POST /api/analysis/audio/        → analyze audio file
  POST /api/analysis/video/        → analyze video frame (base64)
  POST /api/analysis/multimodal/   → all modalities combined
  GET  /api/analysis/graph/        → emotion trend over time (for graph page)
  GET  /api/analysis/calendar/     → per-day dominant emotion (for calendar page)
  GET  /api/analysis/history/      → paginated result history
"""

import base64
from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models.functions import TruncDate
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from .models import AnalysisResult
from .serializers import AnalysisResultSerializer
from services.emosense_client import emosense
from services.crisis_handler import check_and_handle_crisis


def _save_result(user, modality, result, input_text="", input_file=None):
    """Helper to persist an EmoSense result."""
    dominant = ""
    if result.get("top"):
        dominant = result["top"][0].get("emotion", "")

    obj = AnalysisResult.objects.create(
        user=user,
        modality=modality,
        input_text=input_text,
        input_file=input_file,
        result=result,
        dominant_emotion=dominant,
        crisis_flagged=result.get("crisis", False),
    )
    return obj


class AnalyzeTextView(APIView):
    """POST /api/analysis/text/"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "text is required"}, status=400)

        result = emosense.sync_analyze_text(text=text, top_k=8)
        obj = _save_result(request.user, "text", result, input_text=text)

        # Crisis flag check — log it
        if result.get("crisis"):
            check_and_handle_crisis(request.user.id, result, "")

        return Response({"id": obj.id, "result": result})


class AnalyzeAudioView(APIView):
    """POST /api/analysis/audio/ — multipart file upload"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        audio_file = request.FILES.get("file")
        if not audio_file:
            return Response({"error": "audio file is required"}, status=400)

        transcript = request.data.get("transcript", "")
        audio_bytes = audio_file.read()

        result = emosense.sync_analyze_audio(
            audio_bytes=audio_bytes,
            filename=audio_file.name,
            transcript=transcript,
        )
        obj = _save_result(request.user, "audio", result)
        if result.get("crisis"):
            check_and_handle_crisis(request.user.id, result, "")

        return Response({"id": obj.id, "result": result})


class AnalyzeVideoView(APIView):
    """POST /api/analysis/video/ — base64 frame"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request):
        frame_b64 = request.data.get("frame", "")
        if not frame_b64:
            return Response({"error": "frame (base64) is required"}, status=400)

        transcript = request.data.get("transcript", "")
        result = emosense.sync_analyze_video_frame(
            frame_b64=frame_b64,
            transcript=transcript,
        )
        obj = _save_result(request.user, "video", result)
        if result.get("crisis"):
            check_and_handle_crisis(request.user.id, result, "")

        return Response({"id": obj.id, "result": result})


class AnalyzeMultimodalView(APIView):
    """POST /api/analysis/multimodal/"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        text = request.data.get("text", "")
        frame_b64 = request.data.get("frame_b64", "")
        audio_file = request.FILES.get("audio_file")

        audio_bytes = audio_file.read() if audio_file else None
        audio_filename = audio_file.name if audio_file else "audio.wav"

        result = emosense.sync_analyze_text(text=text) if (text and not audio_bytes and not frame_b64) else \
            emosense._sync_post(
                "/analyze/multimodal",
                files={"audio_file": (audio_filename, audio_bytes, "audio/wav")} if audio_bytes else None,
                data={"text": text, "frame_b64": frame_b64},
            )

        obj = _save_result(request.user, "multimodal", result, input_text=text)
        if result.get("crisis"):
            check_and_handle_crisis(request.user.id, result, "")

        return Response({"id": obj.id, "result": result})


class AnalysisGraphView(APIView):
    """
    GET /api/analysis/graph/?days=30&modality=text

    Returns emotion frequency over time — for the analysis graph page.
    {
      "labels": ["2024-01-01", ...],
      "emotions": {
        "anxiety": [0, 1, 2, ...],
        "joy": [1, 0, 1, ...]
      }
    }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        modality = request.query_params.get("modality", None)
        since = timezone.now() - timedelta(days=days)

        qs = AnalysisResult.objects.filter(user=request.user, created_at__gte=since)
        if modality:
            qs = qs.filter(modality=modality)

        # Aggregate dominant emotions per day
        daily = (
            qs.annotate(date=TruncDate("created_at"))
            .values("date", "dominant_emotion")
            .annotate(count=Count("id"))
            .order_by("date")
        )

        # Build chart-friendly structure
        date_set = sorted({str(r["date"]) for r in daily})
        emotion_map: dict[str, dict[str, int]] = {}
        for row in daily:
            emotion = row["dominant_emotion"] or "unknown"
            date_str = str(row["date"])
            if emotion not in emotion_map:
                emotion_map[emotion] = {d: 0 for d in date_set}
            emotion_map[emotion][date_str] = row["count"]

        return Response({
            "labels": date_set,
            "emotions": {
                emotion: [counts[d] for d in date_set]
                for emotion, counts in emotion_map.items()
            },
        })


class AnalysisCalendarView(APIView):
    """
    GET /api/analysis/calendar/?year=2024&month=1

    Returns per-day dominant emotion for calendar heatmap.
    { "2024-01-01": "joy", "2024-01-02": "anxiety", ... }
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        year = int(request.query_params.get("year", timezone.now().year))
        month = int(request.query_params.get("month", timezone.now().month))

        qs = (
            AnalysisResult.objects
            .filter(user=request.user, created_at__year=year, created_at__month=month)
            .annotate(date=TruncDate("created_at"))
            .values("date", "dominant_emotion")
            .order_by("date")
        )

        # Last dominant emotion per day wins
        calendar_data = {}
        for row in qs:
            calendar_data[str(row["date"])] = row["dominant_emotion"]

        return Response(calendar_data)


class AnalysisHistoryView(ListAPIView):
    """GET /api/analysis/history/"""
    serializer_class = AnalysisResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AnalysisResult.objects.filter(user=self.request.user)
