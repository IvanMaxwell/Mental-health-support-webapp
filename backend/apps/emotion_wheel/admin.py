from django.contrib import admin
from .models import EmotionWheelEntry

@admin.register(EmotionWheelEntry)
class EmotionWheelEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'primary_emotion', 'intensity', 'created_at')
    list_filter = ('primary_emotion', 'intensity')
    search_fields = ('user__email',)
