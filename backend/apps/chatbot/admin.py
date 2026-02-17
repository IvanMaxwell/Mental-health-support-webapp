from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'detected_emotion', 'created_at')
    list_filter = ('role', 'detected_emotion')
    search_fields = ('user__email', 'content')
