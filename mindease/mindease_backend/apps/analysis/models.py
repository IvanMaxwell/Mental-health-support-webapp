from django.db import models
from django.conf import settings


class AnalysisResult(models.Model):
    MODALITY_CHOICES = [
        ("text", "Text"),
        ("audio", "Audio"),
        ("video", "Video"),
        ("multimodal", "Multimodal"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="analysis_results",
    )
    modality = models.CharField(max_length=12, choices=MODALITY_CHOICES)

    # Input snapshot
    input_text = models.TextField(blank=True)
    input_file = models.FileField(upload_to="analysis_inputs/%Y/%m/", null=True, blank=True)

    # Full EmoSense response stored as-is
    result = models.JSONField()

    # Indexed fields for graph/calendar queries (denormalized from result)
    dominant_emotion = models.CharField(max_length=50, blank=True)
    crisis_flagged = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "analysis_results"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} | {self.modality} | {self.dominant_emotion}"
