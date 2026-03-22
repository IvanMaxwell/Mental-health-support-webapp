from rest_framework import serializers
from .models import JournalEntry


class JournalEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalEntry
        fields = (
            "id", "title", "content", "analysis_result",
            "created_at", "updated_at",
        )
        read_only_fields = ("id", "analysis_result", "created_at", "updated_at")
