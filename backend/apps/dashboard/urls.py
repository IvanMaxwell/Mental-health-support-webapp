"""
Dashboard URLs.
"""
from django.urls import path
from .views import DashboardWidgetListView, DashboardWidgetUpdateView

urlpatterns = [
    path('widgets/', DashboardWidgetListView.as_view(), name='dashboard-widgets'),
    path('widgets/<uuid:pk>/', DashboardWidgetUpdateView.as_view(), name='dashboard-widget-detail'),
]
