# train.py
"""
EmoSense Lite — Training Script

Usage:
    python train.py                    # full training
    python train.py --mock             # quick test, no data needed (2 min)
    python train.py --epochs 5         # quick real run
"""

from __future__ import annotations
import argparse, logging, time
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import yaml

from data.loaders import build_datasets
from data.emotions import NUM_CLASSES, IDX2EMOTION
from model.lite_model import EmosenseLite, build_lite_model

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def collate(batch):
    return {
        "input_ids":      torch.stack([b["input_ids"]      for b in batch]),
        "attention_mask": torch.stack([b["attention_mask"] for b in batch]),
        "audio":          torch.stack([b["audio"]          for b in batch]),
        "video":          torch.stack([b["video"]          for b in batch]),
        "labels":         torch.stack([b["labels"]         for b in batch]),
    }


def train(config, args):
    device = torch.device(config.get("device", "cpu"))
    log.info(f"Device: {device}")

    # Datasets
    max_samples = getattr(args, 'max_samples', None)
    train_ds, val_ds, _ = build_datasets(config, use_mock=args.mock, max_samples=max_samples)
    train_loader = DataLoader(train_ds, batch_size=config["batch_size"],
                              shuffle=True,  collate_fn=collate,
                              num_workers=config.get("num_workers", 0))
    val_loader   = DataLoader(val_ds,   batch_size=config["batch_size"],
                              shuffle=False, collate_fn=collate,
                              num_workers=config.get("num_workers", 0))

    # Model (optional resume)
    resume_path = getattr(args, "resume_from", None)
    if resume_path and Path(resume_path).exists():
        log.info(f"Resuming model weights from {resume_path}")
        model = EmosenseLite.load(resume_path, device=str(device)).to(device)
    else:
        model = build_lite_model().to(device)
    total_params = sum(p.numel() for p in model.parameters())
    log.info(f"Parameters: {total_params/1e6:.1f}M")

    # Loss: weighted BCE — rare emotions get higher weight
    pos_weight = torch.ones(NUM_CLASSES).to(device) * 2.0  # mild class imbalance correction
    criterion  = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer  = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=config.get("lr", 2e-4), weight_decay=0.01,
    )
    scheduler  = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=config.get("lr", 2e-4),
        epochs=args.epochs, steps_per_epoch=len(train_loader),
    )

    best_f1    = 0.0
    patience   = config.get("patience", 5)
    no_improve = 0

    for epoch in range(1, args.epochs + 1):
        # ── Train ──────────────────────────────────────────────────────────────
        model.train()
        total_loss = 0.0
        t0 = time.time()
        for step, batch in enumerate(train_loader):
            audio   = batch["audio"].to(device)
            video   = batch["video"].to(device)
            ids     = batch["input_ids"].to(device)
            mask    = batch["attention_mask"].to(device)
            labels  = batch["labels"].to(device)

            out  = model(audio, video, ids, mask)
            loss = criterion(out["logits"], labels)

            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            total_loss += loss.item()

            if step % 50 == 0:
                log.info(f"  Epoch {epoch} step {step}/{len(train_loader)} "
                         f"loss={loss.item():.4f}")

        avg_loss = total_loss / len(train_loader)

        # ── Validate ──────────────────────────────────────────────────────────
        model.eval()
        all_probs, all_labels = [], []
        with torch.inference_mode():
            for batch in val_loader:
                out = model(batch["audio"].to(device), batch["video"].to(device),
                            batch["input_ids"].to(device), batch["attention_mask"].to(device))
                all_probs.append(out["probabilities"].cpu())
                all_labels.append(batch["labels"])

        probs  = torch.cat(all_probs).numpy()
        labels = torch.cat(all_labels).numpy()
        macro_f1 = _macro_f1(probs, labels, model.thresholds.detach().cpu().numpy())

        elapsed = time.time() - t0
        log.info(f"Epoch {epoch}/{args.epochs} | loss={avg_loss:.4f} | "
                 f"val_macro_f1={macro_f1:.4f} | {elapsed:.0f}s")

        # ── Save best ─────────────────────────────────────────────────────────
        if macro_f1 > best_f1:
            best_f1    = macro_f1
            no_improve = 0
            model.save("checkpoints/best_model.pt")
            log.info(f"  ✅ New best: {best_f1:.4f}")
        else:
            no_improve += 1
            if no_improve >= patience:
                log.info(f"Early stopping after {epoch} epochs")
                break

    log.info(f"Training done. Best val macro-F1: {best_f1:.4f}")

    # ── Threshold calibration ─────────────────────────────────────────────────
    log.info("Calibrating per-class thresholds...")
    best_model = EmosenseLite.load("checkpoints/best_model.pt", device=str(device)).to(device)
    best_model.eval()
    _calibrate_thresholds(best_model, val_loader, device)
    best_model.save("checkpoints/best_model.pt")
    log.info("Done ✓")


def _macro_f1(probs, labels, thresholds):
    from sklearn.metrics import f1_score
    preds = (probs >= thresholds).astype(int)
    return f1_score(labels, preds, average="macro", zero_division=0)


def _calibrate_thresholds(model, loader, device, steps=27):
    """Grid search per-class optimal threshold."""
    import numpy as np
    all_probs, all_labels = [], []
    with torch.inference_mode():
        for batch in loader:
            out = model(batch["audio"].to(device), batch["video"].to(device),
                        batch["input_ids"].to(device), batch["attention_mask"].to(device))
            all_probs.append(out["probabilities"].cpu().numpy())
            all_labels.append(batch["labels"].numpy())

    probs  = np.concatenate(all_probs)
    labels = np.concatenate(all_labels)
    best_t = np.full(NUM_CLASSES, 0.35)

    for i in range(NUM_CLASSES):
        best_f1 = 0.0
        for t in np.linspace(0.10, 0.70, steps):
            from sklearn.metrics import f1_score
            preds = (probs[:, i] >= t).astype(int)
            f1    = f1_score(labels[:, i], preds, zero_division=0)
            if f1 > best_f1:
                best_f1  = f1
                best_t[i] = t
        log.info(f"  {IDX2EMOTION[i]:<20} threshold={best_t[i]:.2f}  f1={best_f1:.3f}")

    model.thresholds = torch.tensor(best_t, dtype=torch.float32)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config",       default="configs/config.yaml")
    parser.add_argument("--epochs",       type=int, default=None)
    parser.add_argument("--max-samples",  type=int, default=None,
                        help="Limit training samples (fast CPU training)")
    parser.add_argument("--mock",         action="store_true")
    parser.add_argument("--resume-from",  type=str, default=None,
                        help="Path to checkpoint to resume model weights from")
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    if args.epochs:
        config["epochs"] = args.epochs
    if not args.epochs:
        args.epochs = config["epochs"]

    train(config, args)
