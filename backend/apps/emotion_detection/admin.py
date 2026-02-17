from django.contrib import admin
from .models import EmotionDetection

@admin.register(EmotionDetection)
class EmotionDetectionAdmin(admin.ModelAdmin):
    list_display = ('detected_emotion', 'user', 'source_type', 'confidence_score', 'created_at')
    list_filter = ('detected_emotion', 'source_type')
    search_fields = ('user__email', 'source_text')
