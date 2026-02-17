"""
Activity tracking views.
Section 10: Activity Tracking
"""
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Activity
from .serializers import ActivitySerializer


class ActivityListCreateView(generics.ListCreateAPIView):
    """
    List activities or record new one.
    GET/POST /api/activity/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ActivitySerializer
    
    def get_queryset(self):
        return Activity.objects.filter(
            user=self.request.user,
            is_deleted=False
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ActivityDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete an activity.
    GET/PUT/DELETE /api/activity/{id}/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ActivitySerializer
    
    def get_queryset(self):
        return Activity.objects.filter(
            user=self.request.user,
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save()
