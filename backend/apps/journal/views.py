"""
Journal views with vault-protected entries.
Section 6: Vault & Journal
Section 15: API Endpoints - Journal
"""
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import JournalEntry
from .serializers import JournalEntrySerializer


class JournalListCreateView(generics.ListCreateAPIView):
    """
    List all journal entries or create new one.
    GET/POST /api/journal/
    Section 6.1: All content is encrypted client-side
    """
    permission_classes = [IsAuthenticated]
    serializer_class = JournalEntrySerializer
    
    def get_queryset(self):
        return JournalEntry.objects.filter(
            user=self.request.user,
            is_deleted=False
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class JournalDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete a journal entry.
    GET/PUT/DELETE /api/journal/{id}/
    """
    permission_classes = [IsAuthenticated]
    serializer_class = JournalEntrySerializer
    
    def get_queryset(self):
        return JournalEntry.objects.filter(
            user=self.request.user,
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        # Soft delete
        instance.is_deleted = True
        instance.save()
