"""
Mood tracking views.
Section 7: Mood Tracker
Section 15: API Endpoints - Mood
"""
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import MoodLog
from .serializers import MoodLogSerializer
import uuid


class MoodLogListCreateView(generics.ListCreateAPIView):
    """
    List mood logs or create new one.
    GET/POST /api/mood/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = MoodLogSerializer
    
    def get_queryset(self):
        return MoodLog.objects.filter(
            user=self.request.user,
            is_deleted=False
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        # Generate UUID for photo if uploaded
        photo_uuid = uuid.uuid4() if self.request.FILES.get('photo') else None
        serializer.save(user=self.request.user, photo_uuid=photo_uuid)


class MoodLogDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete a mood log.
    GET/PUT/DELETE /api/mood/{id}/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = MoodLogSerializer
    
    def get_queryset(self):
        return MoodLog.objects.filter(
            user=self.request.user,
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save()
