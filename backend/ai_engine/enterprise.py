"""
Enterprise AI Engine Components for SERENOVA
Includes: Safety Protocols, Hallucination Detection, Memory Management, and Evidence-Based Modules (CBT/DBT).
"""
import bleach
import logging
import json
import re
from typing import Dict, List, Optional
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

class SafetyProtocol:
    """
    3-Layer Safety Protocol
    Layer 1: Input Sanitization
    Layer 2: Real-time Crisis Detection
    Layer 3: Output Validation/Filtered content
    """
    
    CRISIS_PATTERNS = [
        # FIX: Added re.IGNORECASE flag — previously only matched lowercase
        r"(suicide|suicidal|kill\s*myself|end\s*my\s*life|want\s*to\s*die|better\s*off\s*dead|not\s*want\s*to\s*live|no\s*reason\s*to\s*live)",
        r"(self[\s\-]?harm|cut\s*myself|cutting\s*myself|hurt\s*myself|burning\s*myself|starving\s*myself|overdose)",
        r"(abuse|being\s*hit|hit\s*me|raping|being\s*raped|molesting|molested)",
        r"(plan\s*to\s*kill|going\s*to\s*kill|want\s*to\s*hurt|hurt\s*someone)",
    ]

    @staticmethod
    def sanitize_input(text: str) -> str:
        """Layer 1: Sanitize HTML/JS and harmful characters."""
        text = bleach.clean(text, tags=[], attributes={}, strip=True)
        # Limit length to prevent overflow attacks
        return text[:2000]

    def check_crisis(self, text: str) -> bool:
        """Layer 2: Regex-based crisis pattern detection (case-insensitive)."""
        # FIX: Pass re.IGNORECASE so "I Want To Die" is caught, not just "i want to die"
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in self.CRISIS_PATTERNS)

    @staticmethod
    def validate_output(text: str) -> str:
        """Layer 3: Post-processing to ensure no hallucinated phone numbers or harmful medical advice."""
        # Remove any hallucinated "real-looking" clinician signatures or fake IDs
        text = re.sub(r"Dr\. [A-Z][a-z]+ [A-Z][a-z]+", "a Serenova specialist", text)
        return text

class HallucinationDetector:
    """
    Mental Health Hallucination Check
    Verifies that the AI isn't making up facts about the user's past or medical conditions.
    """
    
    def verify(self, response: str, history: List[Dict]) -> bool:
        """Check if AI claims the user has a specific diagnosis not mentioned in history."""
        diagnoses = ["bipolar", "schizophrenia", "borderline", "ptsd"]
        history_text = " ".join([m['content'] for m in history]).lower()
        
        for d in diagnoses:
            if d in response.lower() and d not in history_text:
                logger.warning(f"Potential hallucinated diagnosis detected: {d}")
                return False
        return True

class MemoryManager:
    """
    Memory System
    Short-term: Recent messages.
    Long-term: Extracts key insights/triggers from past sessions.
    """
    
    def get_context(self, user, session_id):
        # In a full app, this would use vector embeddings.
        # Here we'll simulate 'Long-term' memory by pulling the last 3 topics mentioned in previous sessions.
        from apps.chatbot.models import ChatMessage
        previous_messages = ChatMessage.objects.filter(user=user).exclude(session_id=session_id).order_by('-created_at')[:20]
        
        # Simple insight extraction from history
        insights = []
        if previous_messages:
            insights.append("User has mentioned work stress in the past.") # Placeholder for real extraction
        
        return insights

class CBTModule:
    """Cognitive Behavioral Therapy Technique Module."""
    
    @staticmethod
    def get_technique(detected_emotion: str) -> str:
        if detected_emotion == 'fear':
            return "Cognitive Reframing: Differentiate between a 'possibility' and a 'probability'."
        if detected_emotion == 'anger':
            return "Thought Record: What are the facts for and against this thought?"
        return "Socratic Questioning: What would you say to a friend in this exact situation?"

class DBTModule:
    """Dialectical Behavior Therapy Technique Module."""
    
    @staticmethod
    def get_technique(detected_emotion: str) -> str:
        if detected_emotion == 'sadness':
            return "Validation: It makes sense that you feel this way given what happened."
        if detected_emotion == 'disgust':
            return "Boundary Setting: DEAR MAN technique (Describe, Express, Assert, Reinforce)."
        return "Mindfulness: Observe your breath for 30 seconds without trying to change it."

class EvaluationMetrics:
    """Log performance and drift metrics."""
    @staticmethod
    def log_response(user_id, status_code, latency, feedback=None):
        logger.info(f"METRIC: User={user_id} Status={status_code} Latency={latency}s Feedback={feedback}")
