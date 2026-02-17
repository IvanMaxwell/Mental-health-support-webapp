"""
Serializers for User authentication and profile.
Section 15: API Endpoints - Auth
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    User registration serializer.
    Section 15: POST /api/auth/register/
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['email', 'password', 'password_confirm', 'first_name', 'last_name', 'display_name']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            display_name=validated_data.get('display_name', '')
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """User profile serializer."""
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'display_name', 
                  'vault_enabled', 'created_at', 'last_login']
        read_only_fields = ['id', 'created_at', 'last_login']


class VaultSetupSerializer(serializers.Serializer):
    """
    Vault password setup.
    Section 3.2: Client-side hashed vault password
    """
    vault_password_hash = serializers.CharField(max_length=255)
    
    def update(self, instance, validated_data):
        instance.set_vault_password(validated_data['vault_password_hash'])
        return instance


class VaultUnlockSerializer(serializers.Serializer):
    """
    Vault unlock serializer.
    Section 15: POST /api/vault/unlock/
    """
    vault_password_hash = serializers.CharField(max_length=255)
