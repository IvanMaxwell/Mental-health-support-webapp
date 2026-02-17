from django.contrib import admin
from .models import GraphNode, GraphEdge

@admin.register(GraphNode)
class GraphNodeAdmin(admin.ModelAdmin):
    list_display = ('label', 'user', 'node_type', 'weight')
    list_filter = ('node_type',)
    search_fields = ('label', 'user__email')

@admin.register(GraphEdge)
class GraphEdgeAdmin(admin.ModelAdmin):
    list_display = ('source', 'target', 'relation', 'strength')
    list_filter = ('relation',)
