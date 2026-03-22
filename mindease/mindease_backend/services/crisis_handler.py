"""
services/crisis_handler.py

Intercepts EmoSense crisis=True responses.
This runs BEFORE Gemini generates a reply and AFTER,
ensuring crisis users always receive safety resources.
"""

import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def check_and_handle_crisis(
    user_id: int,
    emosense_result: dict,
    gemini_response: str,
) -> tuple[str, bool]:
    """
    Post-processes the Gemini response if EmoSense detected a crisis.

    Returns:
        (final_response: str, was_crisis: bool)
    """
    is_crisis = emosense_result.get("crisis", False)

    if not is_crisis:
        return gemini_response, False

    # Log crisis event (for admin monitoring, not exposed to user)
    logger.warning(
        "CRISIS_FLAG: user_id=%s | emotions=%s | top_score=%s",
        user_id,
        emosense_result.get("emotions", []),
        emosense_result.get("top", [{}])[0].get("score", 0),
    )

    # Append crisis resources to Gemini's response
    crisis_suffix = f"\n\n---\n{settings.CRISIS_RESOURCE_MESSAGE}"
    final_response = gemini_response + crisis_suffix

    return final_response, True
