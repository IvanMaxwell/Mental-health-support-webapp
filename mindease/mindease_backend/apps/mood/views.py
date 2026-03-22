from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Avg, Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta

from .models import MoodEntry
from .serializers import MoodEntrySerializer, MoodGraphSerializer


class MoodEntryListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/mood/entries/    → paginated mood log
    POST /api/mood/entries/    → log a new mood entry
    """
    serializer_class = MoodEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MoodEntry.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class MoodEntryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET/PATCH/DELETE /api/mood/entries/<id>/
    """
    serializer_class = MoodEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MoodEntry.objects.filter(user=self.request.user)


class MoodGraphView(APIView):
    """
    GET /api/mood/graph/?days=30
    Returns daily averages for mood graph rendering.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        since = timezone.now() - timedelta(days=days)

        data = (
            MoodEntry.objects
            .filter(user=request.user, created_at__gte=since)
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(avg_score=Avg("mood_score"), entry_count=Count("id"))
            .order_by("date")
        )

        serializer = MoodGraphSerializer(data, many=True)
        return Response(serializer.data)
