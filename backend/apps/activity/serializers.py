"""
Activity trackers serializers.
Section 10: Activity Tracking
"""
from rest_framework import serializers
from .models import Activity


class ActivitySerializer(serializers.ModelSerializer):
    """Activity tracking serializer."""
    
    class Meta:
        model = Activity
        fields = ['id', 'name', 'category', 'duration_minutes', 
                  'calories_burned', 'steps', 'notes', 'mood_log', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
