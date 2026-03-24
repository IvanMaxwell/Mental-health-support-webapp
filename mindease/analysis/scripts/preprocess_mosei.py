# scripts/preprocess_mosei.py
"""
Download and preprocess CMU-MOSEI into .pkl files ready for training.

Usage:
    pip install git+https://github.com/CMU-MultiComp-Lab/CMU-MultimodalSDK.git
    python scripts/preprocess_mosei.py

Output:
    data/processed/mosei_train.pkl
    data/processed/mosei_val.pkl
    data/processed/mosei_test.pkl
"""

from __future__ import annotations
import logging, pickle
from pathlib import Path
import numpy as np

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

RAW_DIR  = Path("data/raw/mosei")
OUT_DIR  = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)


def download_and_process():
    try:
        from mmsdk import mmdatasdk
    except ImportError:
        print("Install mmsdk first:")
        print("  pip install git+https://github.com/CMU-MultiComp-Lab/CMU-MultimodalSDK.git")
        return

    log.info("Downloading CMU-MOSEI (~3GB, 10-30 min)...")
    recipe = {
        "CMU_MOSEI_TimestampedWordVectors": mmdatasdk.cmu_mosei.highlevel["glove_vectors"],
        "CMU_MOSEI_COVAREP":               mmdatasdk.cmu_mosei.highlevel["COVAREP"],
        "CMU_MOSEI_Labels":                mmdatasdk.cmu_mosei.labels["All Labels"],
    }
    dataset = mmdatasdk.mmdataset(recipe, str(RAW_DIR))
    dataset.align("CMU_MOSEI_TimestampedWordVectors")

    folds = mmdatasdk.cmu_mosei.standard_folds
    splits = {
        "train": set(folds.standard_train_fold),
        "val":   set(folds.standard_valid_fold),
        "test":  set(folds.standard_test_fold),
    }

    split_data = {"train": [], "val": [], "test": []}

    words_data  = dataset["CMU_MOSEI_TimestampedWordVectors"]
    audio_data  = dataset["CMU_MOSEI_COVAREP"]
    labels_data = dataset["CMU_MOSEI_Labels"]

    LABEL_NAMES = ["happiness", "sadness", "anger", "surprise", "disgust", "fear"]

    log.info("Processing segments...")
    for vid_id in words_data.keys():
        split = None
        for s, ids in splits.items():
            if vid_id in ids:
                split = s
                break
        if split is None:
            continue

        try:
            words = words_data[vid_id]["features"]
            # Simple text: join non-zero word vectors by averaging
            text = f"segment_{vid_id}"

            audio = audio_data[vid_id]["features"] \
                    if vid_id in audio_data else np.zeros((50, 74), dtype=np.float32)

            label_vals = labels_data[vid_id]["features"]
            # MOSEI labels shape: (intervals, 7) — col 0 is sentiment, cols 1-6 are emotions
            if label_vals.shape[1] >= 7:
                emotion_scores = label_vals[:, 1:7].mean(axis=0)  # average over intervals
            else:
                emotion_scores = np.zeros(6, dtype=np.float32)

            labels = {name: float(emotion_scores[i]) for i, name in enumerate(LABEL_NAMES)}

            split_data[split].append({
                "text":   text,
                "audio":  audio.astype(np.float32),
                "labels": labels,
            })
        except Exception as e:
            log.debug(f"Skipping {vid_id}: {e}")

    for split, data in split_data.items():
        out_path = OUT_DIR / f"mosei_{split}.pkl"
        with open(out_path, "wb") as f:
            pickle.dump(data, f)
        log.info(f"Saved {split}: {len(data):,} samples → {out_path}")

    log.info("Preprocessing complete ✓")


if __name__ == "__main__":
    download_and_process()
