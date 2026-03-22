"""
services/emosense_client.py

HTTP client for the EmoSense Lite FastAPI microservice.
Django calls this; the ML service runs separately on EMOSENSE_BASE_URL.

Usage:
    from services.emosense_client import emosense

    result = await emosense.analyze_text("I feel anxious today", context=["prev msg"])
    result = await emosense.analyze_audio(audio_bytes, filename="voice.wav")
    result = await emosense.analyze_video_frame(frame_b64)
    result = await emosense.analyze_multimodal(text=..., audio_bytes=..., frame_b64=...)
"""

import httpx
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# EmoSense response shape (mirrors your model output):
#
# {
#   "emotions": ["anxiety", "sadness"],
#   "top": [{"emotion": "anxiety", "score": 0.82}, ...],
#   "scores": {"admiration": 0.02, "anxiety": 0.82, ...},
#   "dominant": "negative",
#   "crisis": false,
#   "tone": "empathetic_gentle",
#   "processing_ms": 45.2,
#   "gate_weights": {"audio": 0.33, "video": 0.33, "text": 0.34}
# }
# ─────────────────────────────────────────────────────────────────────────────


class EmoSenseClient:
    """
    Thin async HTTP wrapper around the EmoSense FastAPI service.
    Uses httpx.AsyncClient for non-blocking calls from Django async views.
    For sync views, use the _sync_* methods.
    """

    def __init__(self):
        self.base_url = settings.EMOSENSE_BASE_URL
        self.timeout = settings.EMOSENSE_TIMEOUT

    # ── Async methods (use in async Django views / ASGI) ─────────────────────

    async def analyze_text(
        self,
        text: str,
        context: list[str] | None = None,
        top_k: int = 8,
    ) -> dict:
        """POST /analyze/text"""
        payload = {"text": text, "context": context or [], "top_k": top_k}
        return await self._async_post("/analyze/text", json=payload)

    async def analyze_audio(
        self,
        audio_bytes: bytes,
        filename: str = "audio.wav",
        transcript: str = "",
    ) -> dict:
        """POST /analyze/audio — multipart/form-data"""
        files = {"file": (filename, audio_bytes, "audio/wav")}
        data = {"transcript": transcript}
        return await self._async_post("/analyze/audio", files=files, data=data)

    async def analyze_video_frame(
        self,
        frame_b64: str,
        transcript: str = "",
    ) -> dict:
        """POST /analyze/frame"""
        payload = {"frame": frame_b64, "transcript": transcript}
        return await self._async_post("/analyze/frame", json=payload)

    async def analyze_multimodal(
        self,
        text: str = "",
        audio_bytes: bytes | None = None,
        audio_filename: str = "audio.wav",
        frame_b64: str = "",
    ) -> dict:
        """POST /analyze/multimodal — multipart/form-data"""
        files = {}
        data = {"text": text, "frame_b64": frame_b64}
        if audio_bytes:
            files["audio_file"] = (audio_filename, audio_bytes, "audio/wav")
        return await self._async_post("/analyze/multimodal", files=files or None, data=data)

    # ── Sync methods (use in sync Django views / WSGI) ────────────────────────

    def sync_analyze_text(
        self,
        text: str,
        context: list[str] | None = None,
        top_k: int = 8,
    ) -> dict:
        payload = {"text": text, "context": context or [], "top_k": top_k}
        return self._sync_post("/analyze/text", json=payload)

    def sync_analyze_audio(
        self,
        audio_bytes: bytes,
        filename: str = "audio.wav",
        transcript: str = "",
    ) -> dict:
        files = {"file": (filename, audio_bytes, "audio/wav")}
        data = {"transcript": transcript}
        return self._sync_post("/analyze/audio", files=files, data=data)

    def sync_analyze_video_frame(self, frame_b64: str, transcript: str = "") -> dict:
        payload = {"frame": frame_b64, "transcript": transcript}
        return self._sync_post("/analyze/frame", json=payload)

    # ── Internal helpers ──────────────────────────────────────────────────────

    async def _async_post(self, path: str, **kwargs) -> dict:
        url = f"{self.base_url}{path}"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(url, **kwargs)
                resp.raise_for_status()
                return resp.json()
        except httpx.TimeoutException:
            logger.error("EmoSense timeout: %s", path)
            return self._fallback_response("timeout")
        except httpx.HTTPStatusError as e:
            logger.error("EmoSense HTTP error %s: %s", e.response.status_code, path)
            return self._fallback_response("http_error")
        except Exception as e:
            logger.error("EmoSense unexpected error: %s — %s", type(e).__name__, e)
            return self._fallback_response("unknown")

    def _sync_post(self, path: str, **kwargs) -> dict:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(url, **kwargs)
                resp.raise_for_status()
                return resp.json()
        except httpx.TimeoutException:
            logger.error("EmoSense timeout: %s", path)
            return self._fallback_response("timeout")
        except Exception as e:
            logger.error("EmoSense error: %s — %s", type(e).__name__, e)
            return self._fallback_response("unknown")

    @staticmethod
    def _fallback_response(reason: str) -> dict:
        """
        Safe fallback when EmoSense is unreachable.
        Never let ML service failure crash the main app.
        """
        return {
            "emotions": [],
            "top": [],
            "scores": {},
            "dominant": "unknown",
            "crisis": False,          # IMPORTANT: conservative default
            "tone": "empathetic_gentle",
            "processing_ms": 0,
            "gate_weights": {},
            "error": reason,
            "available": False,
        }

    async def health_check(self) -> bool:
        """Check if EmoSense service is up."""
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                resp = await client.get(f"{self.base_url}/health")
                return resp.status_code == 200
        except Exception:
            return False


# Singleton — import this everywhere
emosense = EmoSenseClient()
