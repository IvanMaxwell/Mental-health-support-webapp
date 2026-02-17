from django.contrib import admin
from .models import Activity

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'category', 'duration_minutes', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('user__email', 'name')
