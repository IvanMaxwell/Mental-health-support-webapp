from rest_framework import serializers
from .models import AnalysisResult


class AnalysisResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisResult
        fields = (
            "id", "modality", "result", "dominant_emotion",
            "crisis_flagged", "created_at",
        )
        read_only_fields = fields
