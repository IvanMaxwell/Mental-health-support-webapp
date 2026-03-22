from django.db import models
from django.conf import settings


class Photo(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="photos",
    )
    image = models.ImageField(upload_to="photo_dump/%Y/%m/")
    caption = models.CharField(max_length=255, blank=True)
    # Optional: tag with mood or emotion
    mood_tag = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "photos"
        ordering = ["-created_at"]
