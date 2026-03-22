from rest_framework import serializers
from .models import MoodEntry


class MoodEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodEntry
        fields = (
            "id", "mood_score", "note", "photo",
            "analysis_result", "created_at",
        )
        read_only_fields = ("id", "analysis_result", "created_at")


class MoodGraphSerializer(serializers.Serializer):
    """
    Aggregated data for the mood graph.
    Returns list of {date, avg_score} for the requested date range.
    """
    date = serializers.DateField()
    avg_score = serializers.FloatField()
    entry_count = serializers.IntegerField()
