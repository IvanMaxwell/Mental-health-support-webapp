"""
Graph models for knowledge/emotion graph visualization.
Section 12: Knowledge Graph
"""
import uuid
from django.db import models
from django.conf import settings


class GraphNode(models.Model):
    """
    Nodes in the user's personal knowledge/emotion graph.
    Section 12.1: Visualization of connected concepts
    """
    NODE_TYPES = [
        ('emotion', 'Emotion'),
        ('topic', 'Topic'),
        ('person', 'Person'),
        ('place', 'Place'),
        ('activity', 'Activity'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='graph_nodes')
    
    # Node properties
    label = models.CharField(max_length=100)
    node_type = models.CharField(max_length=50, choices=NODE_TYPES)
    weight = models.FloatField(default=1.0)
    
    # Connections
    connected_nodes = models.ManyToManyField('self', through='GraphEdge', symmetrical=False)
    
    class Meta:
        db_table = 'graph_nodes'
        unique_together = [['user', 'label', 'node_type']]
    
    def __str__(self):
        return f"{self.label} ({self.node_type})"


class GraphEdge(models.Model):
    """
    Edges connecting nodes in the graph.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.ForeignKey(GraphNode, on_delete=models.CASCADE, related_name='outbound_edges')
    target = models.ForeignKey(GraphNode, on_delete=models.CASCADE, related_name='inbound_edges')
    
    relation = models.CharField(max_length=100, help_text="Relationship type e.g., 'caused', 'related_to'")
    strength = models.FloatField(default=1.0)
    
    class Meta:
        db_table = 'graph_edges'
        unique_together = [['source', 'target', 'relation']]
    
    def __str__(self):
        return f"{self.source.label} -> {self.target.label} ({self.relation})"
