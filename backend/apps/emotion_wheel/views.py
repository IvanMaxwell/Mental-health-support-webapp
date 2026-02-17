"""
Emotion wheel views.
Section 9: Emotion Wheel API
"""
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import EmotionWheelEntry
from .serializers import EmotionWheelEntrySerializer


class EmotionWheelEntryListCreateView(generics.ListCreateAPIView):
    """
    List or create detailed emotion entries.
    GET/POST /api/emotion-wheel/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = EmotionWheelEntrySerializer
    
    def get_queryset(self):
        return EmotionWheelEntry.objects.filter(
            user=self.request.user,
            is_deleted=False
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class EmotionWheelEntryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete an entry.
    GET/PUT/DELETE /api/emotion-wheel/{id}/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = EmotionWheelEntrySerializer
    
    def get_queryset(self):
        return EmotionWheelEntry.objects.filter(
            user=self.request.user,
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save()
