from django.contrib import admin
from .models import PhotoDump

@admin.register(PhotoDump)
class PhotoDumpAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')
    search_fields = ('user__email',)
