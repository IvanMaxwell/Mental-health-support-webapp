"""
Graph URLs.
"""
from django.urls import path
from .views import GraphNodeListView, GraphEdgeListView

urlpatterns = [
    path('nodes/', GraphNodeListView.as_view(), name='graph-nodes'),
    path('edges/', GraphEdgeListView.as_view(), name='graph-edges'),
]
