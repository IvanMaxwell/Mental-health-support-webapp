# django_client.py
"""
EmoSense Lite — Django Client
═══════════════════════════════════════════════════════════
Drop this single file into your existing Django project.
It calls the standalone EmoSense Lite FastAPI service.

Setup:
    pip install httpx   # or requests — both work

    # settings.py — add one line:
    EMOSENSE_URL = "http://localhost:8100"   # where the service runs

Usage in your views:
    from django_client import emosense

    # Analyze a chat message
    result = emosense.text("I feel so anxious and hopeless today")

    # Analyze audio (pass file bytes)
    result = emosense.audio(audio_bytes, transcript="what they said")

    # Analyze webcam frame (base64 JPEG string)
    result = emosense.frame(jpeg_b64)

    # Full multimodal
    result = emosense.multimodal(text="...", audio_bytes=b"...", frame_b64="...")

    # Use the result
    if result["crisis"]:
        send_therapist_alert(request.user)
    tone = result["tone"]          # how your chatbot should respond
    emotions = result["emotions"]  # list of detected emotion names
═══════════════════════════════════════════════════════════
"""

from __future__ import annotations
import logging
from typing import Dict, List, Optional

log = logging.getLogger("emosense.client")

_FALLBACK = {
    "emotions": [], "dominant": "neutral", "crisis": False,
    "tone": "neutral_supportive", "top": [], "scores": {},
    "gate_weights": {}, "processing_ms": 0, "error": "service_unavailable",
}


class _EmoSenseClient:

    def __init__(self):
        self._base: Optional[str] = None

    def _get_base(self) -> str:
        if self._base is None:
            try:
                from django.conf import settings
                self._base = getattr(settings, "EMOSENSE_URL", "http://localhost:8100").rstrip("/")
            except Exception:
                self._base = "http://localhost:8100"
        return self._base

    def _post_json(self, path: str, payload: dict) -> Dict:
        try:
            import httpx
            r = httpx.post(f"{self._get_base()}{path}", json=payload, timeout=5.0)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            log.warning(f"EmoSense [{path}] failed: {e}")
            return {**_FALLBACK, "error": str(e)}

    def _post_form(self, path: str, data: dict, files: dict = None) -> Dict:
        try:
            import httpx
            r = httpx.post(f"{self._get_base()}{path}", data=data, files=files, timeout=10.0)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            log.warning(f"EmoSense [{path}] failed: {e}")
            return {**_FALLBACK, "error": str(e)}

    # ── Public API ─────────────────────────────────────────────────────────────

    def text(self, message: str, context: List[str] = None) -> Dict:
        """
        Analyze a chat message. Fastest — ~50-100ms.

        Args:
            message: the user's message
            context: optional list of recent messages for richer analysis

        Returns dict with:
            emotions   — list of detected emotion names
            dominant   — main emotional cluster (positive/negative/fear/cognitive/desire)
            crisis     — True if high-distress emotions detected
            tone       — how your chatbot should respond
            top        — [{"emotion": str, "score": float}, ...]
            scores     — {emotion: score} for all 28 classes
        """
        return self._post_json("/analyze/text", {
            "text":    message,
            "context": context or [],
        })

    def audio(self, audio_bytes: bytes, transcript: str = "") -> Dict:
        """
        Analyze audio bytes (WAV/MP3).

        Args:
            audio_bytes: raw bytes of audio file
            transcript:  optional text transcript to combine with audio
        """
        return self._post_form(
            "/analyze/audio",
            data={"transcript": transcript},
            files={"file": ("audio.wav", audio_bytes, "audio/wav")},
        )

    def frame(self, jpeg_b64: str, transcript: str = "") -> Dict:
        """
        Analyze a webcam frame.

        Args:
            jpeg_b64:   base64-encoded JPEG string (data URI ok)
            transcript: live speech-to-text transcript if available
        """
        return self._post_json("/analyze/frame", {
            "frame":      jpeg_b64,
            "transcript": transcript,
        })

    def multimodal(
        self,
        text:        str   = "",
        audio_bytes: bytes = None,
        frame_b64:   str   = "",
    ) -> Dict:
        """Full multimodal analysis — best accuracy."""
        files = {}
        data  = {"text": text, "frame_b64": frame_b64}
        if audio_bytes:
            files["audio_file"] = ("audio.wav", audio_bytes, "audio/wav")
        return self._post_form("/analyze/multimodal", data=data, files=files or None)

    def is_available(self) -> bool:
        """Check if the service is running."""
        try:
            import httpx
            r = httpx.get(f"{self._get_base()}/health", timeout=2.0)
            return r.status_code == 200
        except Exception:
            return False


# ── Global instance — import this ─────────────────────────────────────────────
emosense = _EmoSenseClient()
