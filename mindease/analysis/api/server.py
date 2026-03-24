# api/server.py
"""
EmoSense Lite — FastAPI REST Server
28-class emotion recognition: text, audio, webcam frame

Run:
    pip install -r requirements.txt
    python api/server.py

Endpoints:
    POST /analyze/text          → analyze a chat message
    POST /analyze/audio         → analyze an audio file
    POST /analyze/frame         → analyze a webcam JPEG frame (base64)
    POST /analyze/multimodal    → all three combined
    GET  /emotions              → list of all 28 emotion classes
    GET  /health                → server status

Call from your Django app:
    import httpx
    r = httpx.post("http://localhost:8100/analyze/text",
                   json={"text": "I feel so anxious today"})
    result = r.json()
    # result["emotions"]            → ["anxiety", "sadness"]
    # result["dominant"]            → "negative"
    # result["crisis"]              → False
    # result["top"]                 → [{"emotion": "...", "score": 0.82}, ...]
"""

from __future__ import annotations
import base64, logging, os, sys, tempfile, time
from pathlib import Path
from typing import Dict, List, Optional

from contextlib import asynccontextmanager

import numpy as np
import torch
import yaml
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent.parent))

from data.emotions import EMOTIONS, NUM_CLASSES, get_cluster, IDX2EMOTION
from model.lite_model import EmosenseLite, build_lite_model

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_model()
    yield

# ── App ────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="EmoSense Lite",
    description="Lightweight 28-class emotion recognition — text, audio, webcam",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ── Global model ───────────────────────────────────────────────────────────────

_model:  Optional[EmosenseLite] = None
_config: Dict = {}
_tok    = None
_start  = time.time()


def get_model() -> EmosenseLite:
    global _model, _config, _tok
    if _model is None:
        config_path = os.environ.get("CONFIG_PATH", "configs/config.yaml")
        ckpt_path   = os.environ.get("CHECKPOINT",  "checkpoints/best_model.pt")

        with open(config_path) as f:
            _config = yaml.safe_load(f)

        if Path(ckpt_path).exists():
            log.info(f"Loading trained model from {ckpt_path}")
            _model = EmosenseLite.load(ckpt_path)
        else:
            log.warning("No checkpoint found — using untrained model (train first!)")
            _model = build_lite_model()

        _model.eval()

        from transformers import DistilBertTokenizerFast
        _tok = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
        log.info(f"Model ready ✓ — {NUM_CLASSES} classes")
    return _model


# ── Helpers ────────────────────────────────────────────────────────────────────

def _tokenize(text: str):
    return _tok(
        [text or ""], padding="max_length", truncation=True,
        max_length=_config.get("text", {}).get("max_length", 128),
        return_tensors="pt",
    )

def _zero_audio():
    return torch.zeros(1, _config.get("audio", {}).get("max_len", 150), 88)

def _zero_video():
    return torch.zeros(1, _config.get("video", {}).get("max_frames", 75), 136)

def _enrich(result: Dict) -> Dict:
    """Add mental-health-friendly fields to every response."""
    top = result.get("top_k", [])
    dominant = _dominant_cluster(top)
    result["dominant"]  = dominant
    result["crisis"]    = _is_crisis(result)
    result["tone"]      = _tone(dominant, result["crisis"])
    result["top"]       = [{"emotion": e, "score": round(s, 4)} for e, s in top]
    del result["top_k"]
    result["processing_ms"] = result.pop("processing_ms", 0)
    return result

def _dominant_cluster(top: List) -> str:
    scores = {}
    for e, s in top[:6]:
        c = get_cluster(e)
        scores[c] = scores.get(c, 0) + s
    return max(scores, key=scores.get) if scores else "neutral"

def _is_crisis(result: Dict) -> bool:
    CRISIS = {"grief", "fear", "nervousness", "remorse", "sadness", "disgust"}
    emotions = set(result.get("emotions", []))
    scores   = result.get("scores", {})
    return (bool(emotions & CRISIS) and
            any(scores.get(e, 0) > 0.65 for e in emotions & CRISIS))

def _tone(cluster: str, crisis: bool) -> str:
    if crisis:              return "crisis_support"
    if cluster == "negative": return "empathetic_gentle"
    if cluster == "fear":     return "reassuring"
    if cluster == "positive": return "warm_celebratory"
    if cluster == "cognitive":return "curious_engaged"
    return "neutral_supportive"

def _extract_audio(audio_bytes: bytes) -> Optional[torch.Tensor]:
    try:
        max_len = _config.get("audio", {}).get("max_len", 150)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes); tmp = f.name
        try:
            import librosa
            y, sr = librosa.load(tmp, sr=16000)
            mfcc  = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40).T  # (T, 40)
            spec  = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=48)
            spec  = librosa.power_to_db(spec).T  # (T, 48)
            T     = min(mfcc.shape[0], spec.shape[0])
            feats = np.concatenate([mfcc[:T], spec[:T]], axis=1)  # (T, 88)
        finally:
            os.unlink(tmp)
        if feats.shape[0] > max_len:   feats = feats[:max_len]
        elif feats.shape[0] < max_len: feats = np.pad(feats, ((0, max_len-feats.shape[0]), (0,0)))
        return torch.from_numpy(feats).unsqueeze(0).float()
    except Exception as e:
        log.warning(f"Audio extraction failed: {e}"); return None

_whisper_model = None

def _transcribe(audio_bytes: bytes) -> str:
    try:
        import whisper
        global _whisper_model
        if _whisper_model is None:
            _whisper_model = whisper.load_model("tiny", device="cpu")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            tmp = f.name
        try:
            result = _whisper_model.transcribe(tmp, fp16=False)
            return result["text"].strip()
        finally:
            os.unlink(tmp)
    except Exception as e:
        log.warning(f"Audio transcription failed: {e}")
        return ""

def _extract_frame(jpeg_bytes: bytes) -> Optional[torch.Tensor]:
    try:
        import cv2, mediapipe as mp
        max_frames = _config.get("video", {}).get("max_frames", 75)
        arr   = np.frombuffer(jpeg_bytes, np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if frame is None: return None
        KEY = [162,234,93,58,172,136,149,148,152,377,378,365,397,288,323,454,
               389,71,63,105,66,107,336,296,334,293,301,168,197,5,4,75,97,2,
               326,305,33,160,158,133,153,144,362,385,387,263,373,380,61,39,
               37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87]
        fm  = mp.solutions.face_mesh.FaceMesh(static_image_mode=True,
                  max_num_faces=1, min_detection_confidence=0.4)
        res = fm.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        fm.close()
        if res.multi_face_landmarks:
            lms = res.multi_face_landmarks[0].landmark
            pts = []
            for i in KEY: pts.extend([lms[i].x, lms[i].y])
            lm = np.array(pts, dtype=np.float32)
        else:
            lm = np.zeros(136, dtype=np.float32)
        seq = np.tile(lm, (max_frames, 1))
        return torch.from_numpy(seq).unsqueeze(0).float()
    except Exception as e:
        log.warning(f"Frame extraction failed: {e}"); return None

def _run(audio=None, video=None, text="") -> Dict:
    model = get_model()
    t0    = time.time()
    enc   = _tokenize(text)
    a_t   = audio if audio is not None else _zero_audio()
    v_t   = video if video is not None else _zero_video()
    with torch.inference_mode():
        result = model.predict(a_t, v_t, enc["input_ids"], enc["attention_mask"])
    result["processing_ms"] = round((time.time() - t0) * 1000, 1)
    return _enrich(result)


# ── Pydantic schemas ───────────────────────────────────────────────────────────

class TextRequest(BaseModel):
    text:    str
    top_k:   int = 8
    context: List[str] = []   # recent chat history for richer text signal

class FrameRequest(BaseModel):
    frame:      str            # base64 JPEG
    transcript: str = ""


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    m = get_model()
    return {"status": "ok", "model_ready": m is not None,
            "n_classes": NUM_CLASSES, "uptime_s": round(time.time()-_start, 1)}


@app.get("/emotions")
def list_emotions():
    return {"emotions": EMOTIONS, "count": NUM_CLASSES}


@app.post("/analyze/text")
def analyze_text(req: TextRequest):
    """
    Analyze a chat message.
    Pass recent messages in `context` for better accuracy.

    Example (from Django):
        import httpx
        r = httpx.post("http://localhost:8100/analyze/text", json={
            "text": message,
            "context": last_3_messages,
        })
        result = r.json()
    """
    try:
        text = (" ".join(req.context[-3:]) + " ").lstrip() + req.text if req.context else req.text
        return _run(text=text)
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/analyze/audio")
async def analyze_audio(
    file:       UploadFile = File(...),
    transcript: str        = Form(default=""),
):
    """
    Analyze an audio file (WAV, MP3, M4A).
    Optionally pass a transcript for combined text+audio analysis.
    """
    try:
        audio_bytes   = await file.read()
        audio_tensor  = _extract_audio(audio_bytes)
        
        # Fallback to Whisper if no transcript provided since we lack MOSEI data
        if not transcript.strip():
            transcript = _transcribe(audio_bytes)
            log.info(f"Auto-transcribed audio: '{transcript}'")
            
        res = _run(audio=audio_tensor, text=transcript)
        res["transcript"] = transcript
        return res
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/analyze/frame")
def analyze_frame(req: FrameRequest):
    """
    Analyze a webcam JPEG frame (base64 encoded).
    Call this from your frontend every 1-2 seconds.

    Example (JavaScript):
        const jpeg = canvas.toDataURL("image/jpeg", 0.7);
        fetch("/emosense/analyze/frame", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ frame: jpeg, transcript: liveTranscript })
        });
    """
    try:
        b64 = req.frame
        if "," in b64: b64 = b64.split(",", 1)[1]
        video_tensor = _extract_frame(base64.b64decode(b64))
        return _run(video=video_tensor, text=req.transcript)
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/analyze/multimodal")
async def analyze_multimodal(
    text:        str                  = Form(default=""),
    audio_file:  Optional[UploadFile] = File(default=None),
    frame_b64:   str                  = Form(default=""),
):
    """
    Full multimodal: audio file + webcam frame + text, all optional.
    Use for session summaries or when all three are available.
    """
    try:
        audio_t = None
        video_t = None
        if audio_file and audio_file.filename:
            audio_t = _extract_audio(await audio_file.read())
        if frame_b64:
            b64 = frame_b64.split(",",1)[1] if "," in frame_b64 else frame_b64
            video_t = _extract_frame(base64.b64decode(b64))
        return _run(audio=audio_t, video=video_t, text=text)
    except Exception as e:
        raise HTTPException(500, str(e))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.server:app", host="0.0.0.0", port=8100, reload=False)
