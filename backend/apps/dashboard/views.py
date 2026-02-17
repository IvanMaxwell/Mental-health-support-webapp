"""
Dashboard views for personalized layout.
Section 11: Dashboard API
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import DashboardWidget
from .serializers import DashboardWidgetSerializer


class DashboardWidgetListView(generics.ListCreateAPIView):
    """
    Get user's dashboard widgets or add new ones.
    GET/POST /api/dashboard/widgets/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = DashboardWidgetSerializer
    
    def get_queryset(self):
        return DashboardWidget.objects.filter(user=self.request.user).order_by('order')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DashboardWidgetUpdateView(generics.UpdateAPIView, generics.DestroyAPIView):
    """
    Update or delete a widget.
    PATCH/DELETE /api/dashboard/widgets/{id}/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = DashboardWidgetSerializer
    
    def get_queryset(self):
        return DashboardWidget.objects.filter(user=self.request.user)
