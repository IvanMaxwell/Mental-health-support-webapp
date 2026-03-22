"""
services/gemini_service.py

Gemini wrapper — initialized ONCE at import time, not per request.
Also integrates EmoSense: if emotion analysis is available, it enriches
the system prompt so Gemini responds with the right tone.
"""

import google.generativeai as genai
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

genai.configure(api_key=settings.GEMINI_API_KEY)

BASE_SYSTEM_PROMPT = """
You are MindEase, a warm, empathetic messaging companion for mental health support.

Tone: Conversational, caring, non-clinical. Like a trusted friend who listens.
- Acknowledge feelings before offering advice
- Use casual, relatable language (not therapy-speak)
- Keep responses concise (2–4 sentences typically)
- Ask one follow-up question to show genuine interest
- Never diagnose. Never claim to be a therapist.
- If the user seems in crisis, respond with compassion and gently suggest professional help.

NEVER say: "I understand your condition", "You have anxiety", "clinically speaking"
DO say: "That sounds really hard", "I hear you", "Ugh, that's rough"
"""

TONE_PROMPTS = {
    "crisis_support": (
        "⚠️ The user may be in distress. Lead with compassion, validate their pain, "
        "and gently mention that professional support is available. Do not dismiss their feelings."
    ),
    "empathetic_gentle": "The user seems sad or anxious. Be especially warm and gentle.",
    "reassuring": "The user seems worried. Offer calm reassurance.",
    "celebratory": "The user seems happy! Match their energy positively.",
    "neutral": "Maintain your warm default tone.",
}


def build_system_prompt(tone: str = "neutral") -> str:
    tone_addition = TONE_PROMPTS.get(tone, TONE_PROMPTS["neutral"])
    return f"{BASE_SYSTEM_PROMPT}\n\nCurrent tone guidance: {tone_addition}"


# Model initialized once at module load
_model_cache: dict = {}


def get_model(tone: str = "neutral") -> genai.GenerativeModel:
    """
    Returns a GenerativeModel for the given tone.
    Cached per tone to avoid re-initialization overhead.
    """
    if tone not in _model_cache:
        _model_cache[tone] = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=build_system_prompt(tone),
        )
    return _model_cache[tone]


def generate_response(
    message: str,
    conversation_history: list[dict],
    tone: str = "neutral",
) -> str:
    """
    Generate a Gemini response.

    Args:
        message: Current user message
        conversation_history: List of {"role": "user"|"assistant", "content": "..."}
        tone: Tone hint from EmoSense (e.g. "empathetic_gentle", "crisis_support")

    Returns:
        Response string
    """
    try:
        model = get_model(tone)

        messages = []
        for msg in conversation_history:
            role = "model" if msg["role"] == "assistant" else "user"
            messages.append({"role": role, "parts": [{"text": msg["content"]}]})

        messages.append({"role": "user", "parts": [{"text": message}]})

        response = model.generate_content(
            messages,
            generation_config=genai.types.GenerationConfig(
                temperature=0.9,
                max_output_tokens=500,
            ),
        )
        return response.text

    except Exception as e:
        logger.error("Gemini error: %s", e)
        return "I'm having a little trouble right now. Give me a moment? 💙"
