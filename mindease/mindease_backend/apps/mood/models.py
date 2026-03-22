from django.db import models
from django.conf import settings


class MoodEntry(models.Model):
    MOOD_CHOICES = [
        (1, "Very Low"),
        (2, "Low"),
        (3, "Neutral"),
        (4, "Good"),
        (5, "Great"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mood_entries",
    )
    mood_score = models.PositiveSmallIntegerField(choices=MOOD_CHOICES)
    note = models.TextField(blank=True)

    # Optional: attach an EmoSense analysis result to a mood entry
    analysis_result = models.JSONField(null=True, blank=True)

    photo = models.ImageField(upload_to="mood_photos/%Y/%m/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mood_entries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} — {self.mood_score} @ {self.created_at:%Y-%m-%d}"
