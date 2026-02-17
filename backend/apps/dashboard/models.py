"""
Dashboard models for user preferences.
Section 11: Dashboard
"""
import uuid
from django.db import models
from django.conf import settings


class DashboardWidget(models.Model):
    """
    User-configurable dashboard widgets.
    Section 11.1: Customizable Layout
    """
    WIDGET_TYPES = [
        ('mood_chart', 'Mood Chart'),
        ('recent_journal', 'Recent Journal Entry'),
        ('activity_summary', 'Activity Summary'),
        ('affirmation', 'Daily Affirmation'),
        ('crisis_resources', 'Crisis Resources'),
        ('emotion_wheel', 'Emotion Wheel'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dashboard_widgets')
    
    # Widget Configuration
    widget_type = models.CharField(max_length=50, choices=WIDGET_TYPES)
    title = models.CharField(max_length=100, blank=True)
    
    # Layout
    order = models.IntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    width = models.IntegerField(default=12, help_text="Grid width (1-12)")
    
    class Meta:
        db_table = 'dashboard_widgets'
        ordering = ['order']
        unique_together = [['user', 'widget_type']]  # One of each type per user for now
        verbose_name = 'Dashboard Widget'
        verbose_name_plural = 'Dashboard Widgets'

    def __str__(self):
        return f"{self.get_widget_type_display()} - {self.user.email}"
