"""
Graph views for knowledge visualization.
Section 12: Knowledge Graph API
"""
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import GraphNode, GraphEdge
from .serializers import GraphNodeSerializer, GraphEdgeSerializer


class GraphNodeListView(generics.ListCreateAPIView):
    """
    Get user's knowledge graph nodes.
    GET/POST /api/graph/nodes/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = GraphNodeSerializer
    
    def get_queryset(self):
        return GraphNode.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class GraphEdgeListView(generics.ListCreateAPIView):
    """
    Get or create connections between nodes.
    GET/POST /api/graph/edges/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = GraphEdgeSerializer
    
    def get_queryset(self):
        return GraphEdge.objects.filter(source__user=self.request.user)
