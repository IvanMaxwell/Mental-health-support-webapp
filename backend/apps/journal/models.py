"""
Journal models with Fernet encryption.
Section 2.2.2: Journal Entry Model
Section 6: Vault & Encryption
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class JournalEntry(models.Model):
    """
    Encrypted journal entries.
    Content is encrypted using Fernet with key derived from vault_password.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='journal_entries')
    
    # Encrypted content (Section 6.1)
    encrypted_title = models.TextField(blank=True)
    encrypted_content = models.TextField()
    
    # Metadata (NOT encrypted)
    word_count = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'journal_entries'
        ordering = ['-created_at']
        verbose_name = 'Journal Entry'
        verbose_name_plural = 'Journal Entries'
    
    def __str__(self):
        return f"Journal Entry {self.id} - {self.user.email}"
