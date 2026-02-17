"""
Journal serializers with encryption support.
Section 6: Journal & Vault
"""
from rest_framework import serializers
from .models import JournalEntry


class JournalEntrySerializer(serializers.ModelSerializer):
    """
    Journal entry serializer.
    Content is encrypted/decrypted on the client side.
    Server only stores encrypted blobs.
    """
    
    class Meta:
        model = JournalEntry
        fields = ['id', 'encrypted_title', 'encrypted_content', 'word_count', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
