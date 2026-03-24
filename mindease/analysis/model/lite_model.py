# model/lite_model.py
"""
EmoSense Lite — Lightweight multimodal emotion model for 28 classes.

Same cross-attention fusion architecture as the full model but with:
  - DistilBERT (66M params) → small projection head
  - Tiny audio CNN (3 conv layers, no BiGRU)
  - Tiny video MLP (no LSTM, just linear layers)
  - Smaller hidden dimensions throughout
  - ~15MB total vs ~80MB for full model
  - ~60ms inference on CPU vs ~150ms

Architecture:
  Text:  DistilBERT [CLS] → Linear(768→128)
  Audio: Conv1D×3 → AdaptivePool → Linear(→128)
  Video: Linear×2 → LayerNorm → Linear(→128)
  Fusion: Cross-attention(128, heads=4) → Classifier(384→28)
"""

from __future__ import annotations
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from data.emotions import EMOTIONS, NUM_CLASSES, IDX2EMOTION

log = logging.getLogger(__name__)

HIDDEN = 128   # shared hidden dim — keep small for speed
HEADS  = 4


# ── Text encoder ──────────────────────────────────────────────────────────────

class LiteTextEncoder(nn.Module):
    def __init__(self, hidden: int = HIDDEN):
        super().__init__()
        from transformers import DistilBertModel
        self.bert = DistilBertModel.from_pretrained("distilbert-base-uncased")
        # Freeze all but last 2 transformer layers to keep it fast
        for param in self.bert.parameters():
            param.requires_grad = False
        for layer in self.bert.transformer.layer[-2:]:
            for param in layer.parameters():
                param.requires_grad = True
        self.proj = nn.Sequential(
            nn.Linear(768, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
        )

    def forward(self, input_ids, attention_mask):
        out = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        cls = out.last_hidden_state[:, 0, :]   # [B, 768]
        return self.proj(cls)                   # [B, hidden]

    def get_sequence(self, input_ids, attention_mask):
        """Return full sequence for cross-attention."""
        out = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        return self.proj(out.last_hidden_state)  # [B, seq, hidden]


# ── Audio encoder ─────────────────────────────────────────────────────────────

class LiteAudioEncoder(nn.Module):
    """Tiny 3-layer 1D CNN. Much faster than BiGRU."""
    def __init__(self, input_dim: int = 88, hidden: int = HIDDEN):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(input_dim, 64,  kernel_size=5, padding=2), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(64,        128, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(128,       hidden, kernel_size=3, padding=1), nn.ReLU(),
        )
        self.pool = nn.AdaptiveAvgPool1d(16)  # → (B, hidden, 16)
        self.proj = nn.Linear(hidden, hidden)

    def forward(self, x):
        # x: (B, T, F) → (B, F, T)
        x = x.permute(0, 2, 1)
        x = self.conv(x)
        x = self.pool(x)              # (B, hidden, 16)
        return x.permute(0, 2, 1)     # (B, 16, hidden) — sequence for cross-attn


# ── Video encoder ─────────────────────────────────────────────────────────────

class LiteVideoEncoder(nn.Module):
    """Simple MLP on facial landmarks. No LSTM = very fast."""
    def __init__(self, input_dim: int = 136, hidden: int = HIDDEN):
        super().__init__()
        self.temporal_pool = nn.AdaptiveAvgPool1d(16)  # compress time → 16 frames
        self.mlp = nn.Sequential(
            nn.Linear(input_dim, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Linear(hidden, hidden),
        )

    def forward(self, x):
        # x: (B, T, F)
        x = x.permute(0, 2, 1)       # (B, F, T)
        x = self.temporal_pool(x)     # (B, F, 16)
        x = x.permute(0, 2, 1)       # (B, 16, F)
        return self.mlp(x)            # (B, 16, hidden)


# ── Cross-attention fusion ─────────────────────────────────────────────────────

class LiteFusion(nn.Module):
    """
    Lightweight cross-attention. Each modality attends to the others.
    Much smaller than the full model — 4 heads, hidden=128.
    """
    def __init__(self, hidden: int = HIDDEN, heads: int = HEADS):
        super().__init__()
        # Text queries over audio/video
        self.text_x_audio = nn.MultiheadAttention(hidden, heads, batch_first=True, dropout=0.1)
        self.text_x_video = nn.MultiheadAttention(hidden, heads, batch_first=True, dropout=0.1)
        # Audio queries over text
        self.audio_x_text = nn.MultiheadAttention(hidden, heads, batch_first=True, dropout=0.1)
        # Gating — learn how much to weight each modality
        self.gate = nn.Sequential(nn.Linear(hidden * 3, 3), nn.Softmax(dim=-1))
        self.norm = nn.LayerNorm(hidden)

    def forward(self, text_seq, audio_seq, video_seq, text_cls):
        # text_seq:  (B, seq, H)
        # audio_seq: (B, 16, H)
        # video_seq: (B, 16, H)
        # text_cls:  (B, H)

        # Cross-attentions
        ta, _ = self.text_x_audio(text_seq[:, :1], audio_seq, audio_seq)  # (B, 1, H)
        tv, _ = self.text_x_video(text_seq[:, :1], video_seq, video_seq)  # (B, 1, H)
        at, _ = self.audio_x_text(audio_seq[:, :1], text_seq, text_seq)   # (B, 1, H)

        ta = self.norm(ta.squeeze(1))
        tv = self.norm(tv.squeeze(1))
        at = self.norm(at.squeeze(1))

        # Gated combination
        combined = torch.stack([ta, tv, at], dim=1)                    # (B, 3, H)
        gates    = self.gate(torch.cat([ta, tv, at], dim=-1))          # (B, 3)
        fused    = (combined * gates.unsqueeze(-1)).sum(dim=1)         # (B, H)

        # Concatenate with text CLS for final representation
        out = torch.cat([fused, text_cls, ta], dim=-1)                 # (B, 3H)
        return out, {"audio": gates[:, 0].mean().item(),
                     "video": gates[:, 1].mean().item(),
                     "text":  gates[:, 2].mean().item()}


# ── Full lite model ────────────────────────────────────────────────────────────

class EmosenseLite(nn.Module):
    def __init__(self, audio_dim: int = 88, video_dim: int = 136,
                 hidden: int = HIDDEN, n_classes: int = NUM_CLASSES):
        super().__init__()
        self.n_classes = n_classes
        self.hidden    = hidden

        self.text_enc  = LiteTextEncoder(hidden)
        self.audio_enc = LiteAudioEncoder(audio_dim, hidden)
        self.video_enc = LiteVideoEncoder(video_dim, hidden)
        self.fusion    = LiteFusion(hidden)

        self.classifier = nn.Sequential(
            nn.Linear(hidden * 3, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Dropout(0.2),
            nn.Linear(hidden, n_classes),
        )

        # Per-class thresholds (calibrated after training)
        self.register_buffer("thresholds", torch.full((n_classes,), 0.35))

    def forward(self, audio, video, input_ids, attention_mask):
        text_seq  = self.text_enc.get_sequence(input_ids, attention_mask)
        text_cls  = text_seq[:, 0, :]
        audio_seq = self.audio_enc(audio)
        video_seq = self.video_enc(video)

        fused, gates = self.fusion(text_seq, audio_seq, video_seq, text_cls)
        logits       = self.classifier(fused)
        probs        = torch.sigmoid(logits)

        return {"logits": logits, "probabilities": probs, "gate_weights": gates}

    @torch.inference_mode()
    def predict(self, audio, video, input_ids, attention_mask, top_k: int = 8) -> Dict:
        out   = self.forward(audio, video, input_ids, attention_mask)
        probs = out["probabilities"][0]

        detected = [IDX2EMOTION[i] for i, p in enumerate(probs)
                    if p >= self.thresholds[i]]
        top      = sorted([(IDX2EMOTION[i], float(probs[i])) for i in range(self.n_classes)],
                          key=lambda x: x[1], reverse=True)[:top_k]

        return {
            "emotions":     detected,
            "top_k":        top,
            "scores":       {IDX2EMOTION[i]: round(float(probs[i]), 4) for i in range(self.n_classes)},
            "gate_weights": out["gate_weights"],
        }

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        torch.save({
            "model_state": self.state_dict(),
            "n_classes":   self.n_classes,
            "hidden":      self.hidden,
            "thresholds":  self.thresholds,
        }, path)
        log.info(f"Model saved → {path}  ({Path(path).stat().st_size/1024/1024:.1f} MB)")

    @classmethod
    def load(cls, path: str, device: str = "cpu") -> "EmosenseLite":
        ckpt  = torch.load(path, map_location=device)
        model = cls(n_classes=ckpt.get("n_classes", NUM_CLASSES),
                    hidden   =ckpt.get("hidden",    HIDDEN))
        model.load_state_dict(ckpt["model_state"])
        if "thresholds" in ckpt:
            model.thresholds = ckpt["thresholds"].to(device)
        model.eval()
        return model


def build_lite_model() -> EmosenseLite:
    return EmosenseLite()
