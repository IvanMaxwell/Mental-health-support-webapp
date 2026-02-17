from django.contrib import admin
from .models import MoodLog

@admin.register(MoodLog)
class MoodLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'mood_level', 'created_at')
    list_filter = ('mood_level', 'created_at')
    search_fields = ('user__email',)
