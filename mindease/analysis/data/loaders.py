# data/loaders.py
"""
Dataset loaders for EmoSense Lite.
Both datasets map to the same 28-class taxonomy defined in emotions.py.

Usage:
    from data.loaders import build_datasets
    train_ds, val_ds, test_ds = build_datasets(config)
"""

from __future__ import annotations
import logging
import pickle
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
from torch.utils.data import Dataset, ConcatDataset

from data.emotions import (
    goemotion_labels_to_multihot,
    mosei_labels_to_multihot,
    NUM_CLASSES,
)

log = logging.getLogger(__name__)


# ── GoEmotions ────────────────────────────────────────────────────────────────

class GoEmotionsDataset(Dataset):
    """
    Loads GoEmotions from HuggingFace datasets.
    Text-only — audio/video filled with zeros.
    Downloads automatically (~100MB) on first run.
    """
    def __init__(self, split: str = "train", max_length: int = 128,
                 cache_dir: Optional[str] = None, max_samples: Optional[int] = None):
        from datasets import load_dataset
        from transformers import DistilBertTokenizerFast

        log.info(f"Loading GoEmotions [{split}]...")
        ds = load_dataset(
            "google-research-datasets/go_emotions", "simplified",
            split=split,
            cache_dir=cache_dir or "data/raw/goemotion",
        )
        # Subsample if max_samples is set (for fast CPU training)
        if max_samples and max_samples < len(ds):
            ds = ds.select(range(max_samples))
            log.info(f"  Subsampled to {max_samples} samples")
        self.texts  = ds["text"]
        self.labels = [goemotion_labels_to_multihot(l) for l in ds["labels"]]
        self.tok    = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
        self.max_len = max_length
        log.info(f"GoEmotions [{split}]: {len(self.texts):,} samples")

    def __len__(self): return len(self.texts)

    def __getitem__(self, idx):
        enc = self.tok(
            self.texts[idx], padding="max_length", truncation=True,
            max_length=self.max_len, return_tensors="pt",
        )
        return {
            "input_ids":      enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "audio":          torch.zeros(150, 88),   # T=150, F=88
            "video":          torch.zeros(75,  136),  # T=75,  F=136
            "labels":         torch.tensor(self.labels[idx], dtype=torch.float32),
            "has_audio":      False,
            "has_video":      False,
        }


# ── CMU-MOSEI ─────────────────────────────────────────────────────────────────

class MoseiDataset(Dataset):
    """
    Loads preprocessed CMU-MOSEI .pkl files.
    Created by running: python scripts/preprocess_mosei.py

    Each sample has: text, audio (COVAREP features), labels (6 MOSEI emotions)
    We map MOSEI 6 → our 28 classes via mosei_labels_to_multihot().
    """
    def __init__(self, pkl_path: str, max_audio_len: int = 150, max_text_len: int = 128):
        from transformers import DistilBertTokenizerFast

        with open(pkl_path, "rb") as f:
            self.data = pickle.load(f)

        self.tok          = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
        self.max_audio    = max_audio_len
        self.max_text     = max_text_len
        log.info(f"MOSEI loaded: {len(self.data):,} samples from {pkl_path}")

    def __len__(self): return len(self.data)

    def __getitem__(self, idx):
        sample = self.data[idx]

        # Text
        text = sample.get("text", "")
        enc  = self.tok(
            text, padding="max_length", truncation=True,
            max_length=self.max_text, return_tensors="pt",
        )

        # Audio (COVAREP 74-dim → pad to 88)
        audio = sample.get("audio", np.zeros((self.max_audio, 74), dtype=np.float32))
        if audio.shape[1] < 88:
            audio = np.pad(audio, ((0, 0), (0, 88 - audio.shape[1])))
        T = audio.shape[0]
        if T > self.max_audio:   audio = audio[:self.max_audio]
        elif T < self.max_audio: audio = np.pad(audio, ((0, self.max_audio - T), (0, 0)))

        # Labels: MOSEI 6-class → our 28
        mosei_labels = sample.get("labels", {})
        labels = mosei_labels_to_multihot(mosei_labels)

        # Video
        video = sample.get("video", np.zeros((75, 136), dtype=np.float32))

        return {
            "input_ids":      enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "audio":          torch.from_numpy(audio).float(),
            "video":          torch.from_numpy(video).float(),
            "labels":         torch.tensor(labels, dtype=torch.float32),
            "has_audio":      True,
            "has_video":      True,
        }


# ── Mock dataset (for testing without data) ───────────────────────────────────

class MockDataset(Dataset):
    def __init__(self, n: int = 256):
        self.n = n

    def __len__(self): return self.n

    def __getitem__(self, idx):
        return {
            "input_ids":      torch.randint(0, 30522, (128,)),
            "attention_mask": torch.ones(128, dtype=torch.long),
            "audio":          torch.randn(150, 88),
            "video":          torch.randn(75, 136),
            "labels":         (torch.rand(NUM_CLASSES) > 0.85).float(),
            "has_audio":      True,
            "has_video":      True,
        }


# ── Builder ───────────────────────────────────────────────────────────────────

def build_datasets(config: Dict, use_mock: bool = False, max_samples: Optional[int] = None):
    """
    Returns (train, val, test) datasets.
    Combines GoEmotions + MOSEI where available.
    If max_samples is set, each split is subsampled for fast CPU training.
    """
    if use_mock:
        log.info("Using mock dataset")
        return MockDataset(256), MockDataset(64), MockDataset(64)

    max_text  = config.get("text",  {}).get("max_length", 128)
    max_audio = config.get("audio", {}).get("max_len", 150)
    go_cache  = config.get("paths", {}).get("goemotion_cache", "data/raw/goemotion")
    mosei_dir = config.get("paths", {}).get("mosei_processed", "data/processed")
    val_samples = max(max_samples // 4, 64) if max_samples else None

    train_parts, val_parts, test_parts = [], [], []

    # GoEmotions
    try:
        train_parts.append(GoEmotionsDataset("train",      max_text, go_cache, max_samples=max_samples))
        val_parts.append(  GoEmotionsDataset("validation", max_text, go_cache, max_samples=val_samples))
        test_parts.append( GoEmotionsDataset("test",       max_text, go_cache, max_samples=val_samples))
        log.info("GoEmotions ✓")
    except Exception as e:
        log.warning(f"GoEmotions failed: {e}")

    # CMU-MOSEI
    for split, parts in [("train", train_parts), ("val", val_parts), ("test", test_parts)]:
        pkl = Path(mosei_dir) / f"mosei_{split}.pkl"
        if pkl.exists():
            try:
                parts.append(MoseiDataset(str(pkl), max_audio, max_text))
                log.info(f"MOSEI [{split}] ✓")
            except Exception as e:
                log.warning(f"MOSEI [{split}] failed: {e}")

    # Fallback to mock if nothing loaded
    if not train_parts:
        log.warning("No datasets loaded — using mock data")
        return MockDataset(256), MockDataset(64), MockDataset(64)

    def combine(parts):
        return ConcatDataset(parts) if len(parts) > 1 else parts[0]

    return combine(train_parts), combine(val_parts), combine(test_parts)
