"""
Authentication views for SERENOVA.
Section 15: API Endpoints - Authentication
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .serializers import (
    UserRegistrationSerializer, 
    UserSerializer, 
    VaultSetupSerializer,
    VaultUnlockSerializer
)
from django.core.cache import cache
import uuid


class RegisterView(generics.CreateAPIView):
    """
    User registration endpoint.
    POST /api/auth/register/
    """
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """
    User login endpoint.
    POST /api/auth/login/
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_CREDENTIALS',
                    'message': 'Email and password are required'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(request, username=email, password=password)
        
        if user is None:
            return Response({
                'success': False,
                'error': {
                    'code': 'INVALID_CREDENTIALS',
                    'message': 'Invalid email or password'
                }
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }
        })


class VaultUnlockView(APIView):
    """
    Unlock vault and create session token.
    POST /api/vault/unlock/
    Section 6.1: Vault session token stored in memory
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = VaultUnlockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        vault_password_hash = serializer.validated_data['vault_password_hash']
        user = request.user
        
        # Verify vault password
        if not user.vault_enabled:
            return Response({
                'success': False,
                'error': {
                    'code': 'VAULT_NOT_ENABLED',
                    'message': 'Vault is not enabled for this user'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not user.verify_vault_password(vault_password_hash):
            return Response({
                'success': False,
                'error': {
                    'code': 'INVALID_VAULT_PASSWORD',
                    'message': 'Invalid vault password'
                }
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Create vault session token (stored in cache for 1 hour)
        vault_session_token = str(uuid.uuid4())
        cache_key = f'vault_session:{user.id}:{vault_session_token}'
        cache.set(cache_key, vault_password_hash, timeout=3600)  # 1 hour
        
        return Response({
            'success': True,
            'data': {
                'vault_session_token': vault_session_token,
                'expires_in': 3600
            }
        })


class VaultSetupView(APIView):
    """
    Setup vault password.
    POST /api/vault/setup/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = VaultSetupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.update(request.user, serializer.validated_data)
        
        return Response({
            'success': True,
            'data': {
                'message': 'Vault password set successfully'
            }
        })


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get/Update user profile.
    GET/PATCH /api/user/profile/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer
    
    def get_object(self):
        return self.request.user
