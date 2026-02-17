"""
Graph serializers.
Section 12: Knowledge Graph
"""
from rest_framework import serializers
from .models import GraphNode, GraphEdge


class GraphEdgeSerializer(serializers.ModelSerializer):
    """Serializer for graph edges."""
    class Meta:
        model = GraphEdge
        fields = ['id', 'source', 'target', 'relation', 'strength']


class GraphNodeSerializer(serializers.ModelSerializer):
    """Serializer for graph nodes."""
    outbound_edges = GraphEdgeSerializer(many=True, read_only=True)
    
    class Meta:
        model = GraphNode
        fields = ['id', 'label', 'node_type', 'weight', 'outbound_edges']
