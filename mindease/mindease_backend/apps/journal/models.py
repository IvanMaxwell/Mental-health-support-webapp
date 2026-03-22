from django.db import models
from django.conf import settings


class JournalEntry(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="journal_entries",
    )
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()

    # EmoSense analysis optionally attached after save
    analysis_result = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "journal_entries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} — {self.title or 'Untitled'}"
