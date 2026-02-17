"""
URL configuration for users app.
Section 15: Auth Endpoints
"""
from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    VaultUnlockView,
    VaultSetupView,
    UserProfileView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('vault/unlock/', VaultUnlockView.as_view(), name='vault-unlock'),
    path('vault/setup/', VaultSetupView.as_view(), name='vault-setup'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
]
