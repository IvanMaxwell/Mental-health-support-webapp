"""
Dashboard serializers.
Section 11: Dashboard customization
"""
from rest_framework import serializers
from .models import DashboardWidget


class DashboardWidgetSerializer(serializers.ModelSerializer):
    """Dashboard widget serializer."""
    
    class Meta:
        model = DashboardWidget
        fields = ['id', 'widget_type', 'title', 'order', 'is_visible', 'width']
        read_only_fields = ['id']
