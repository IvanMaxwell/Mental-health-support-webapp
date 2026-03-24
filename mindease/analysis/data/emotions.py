# data/emotions.py
"""
24 unique emotion classes — merged from the original 33-class list.
Duplicates (Sadness×2, Anger×2, Surprise×2, Disgust×2, Fear×2) merged into one each.

Maps to both GoEmotions (27 labels) and CMU-MOSEI (6 labels).
"""

EMOTIONS = [
    "admiration",     # 0
    "amusement",      # 1
    "anger",          # 2
    "annoyance",      # 3
    "approval",       # 4
    "caring",         # 5
    "confusion",      # 6
    "curiosity",      # 7
    "desire",         # 8
    "disappointment", # 9
    "disapproval",    # 10
    "disgust",        # 11
    "embarrassment",  # 12
    "excitement",     # 13
    "fear",           # 14
    "gratitude",      # 15
    "grief",          # 16
    "happiness",      # 17
    "joy",            # 18
    "love",           # 19
    "nervousness",    # 20
    "optimism",       # 21
    "pride",          # 22
    "realization",    # 23
    "relief",         # 24
    "remorse",        # 25
    "sadness",        # 26
    "surprise",       # 27
]

NUM_CLASSES  = len(EMOTIONS)           # 28 (happiness + joy both kept — distinct GoEmotions labels)
EMOTION2IDX  = {e: i for i, e in enumerate(EMOTIONS)}
IDX2EMOTION  = {i: e for i, e in enumerate(EMOTIONS)}

# ── GoEmotions label mapping ───────────────────────────────────────────────────
# GoEmotions has 27 labels + neutral. We map each to our 28 classes (or drop).
GOEMOTION_TO_OURS = {
    "admiration":     "admiration",
    "amusement":      "amusement",
    "anger":          "anger",
    "annoyance":      "annoyance",
    "approval":       "approval",
    "caring":         "caring",
    "confusion":      "confusion",
    "curiosity":      "curiosity",
    "desire":         "desire",
    "disappointment": "disappointment",
    "disapproval":    "disapproval",
    "disgust":        "disgust",
    "embarrassment":  "embarrassment",
    "excitement":     "excitement",
    "fear":           "fear",
    "gratitude":      "gratitude",
    "grief":          "grief",
    "joy":            "joy",
    "love":           "love",
    "nervousness":    "nervousness",
    "optimism":       "optimism",
    "pride":          "pride",
    "realization":    "realization",
    "relief":         "relief",
    "remorse":        "remorse",
    "sadness":        "sadness",
    "surprise":       "surprise",
    "neutral":        None,            # dropped
    # GoEmotions doesn't have "happiness" — map joy→happiness too for coverage
}

# GoEmotions official 28-label integer index (from HuggingFace dataset)
GOEMOTION_ID_TO_LABEL = [
    "admiration","amusement","anger","annoyance","approval","caring",
    "confusion","curiosity","desire","disappointment","disapproval",
    "disgust","embarrassment","excitement","fear","gratitude","grief",
    "joy","love","nervousness","neutral","optimism","pride","realization",
    "relief","remorse","sadness","surprise",
]

def goemotion_labels_to_multihot(label_ids):
    """Convert GoEmotions label id list → 28-dim multi-hot for our classes."""
    import numpy as np
    vec = np.zeros(NUM_CLASSES, dtype=np.float32)
    for lid in label_ids:
        if lid >= len(GOEMOTION_ID_TO_LABEL):
            continue
        ge_label = GOEMOTION_ID_TO_LABEL[lid]
        our_label = GOEMOTION_TO_OURS.get(ge_label)
        if our_label and our_label in EMOTION2IDX:
            vec[EMOTION2IDX[our_label]] = 1.0
            # joy also activates happiness
            if our_label == "joy" and "happiness" in EMOTION2IDX:
                vec[EMOTION2IDX["happiness"]] = 1.0
    return vec

# ── CMU-MOSEI label mapping ───────────────────────────────────────────────────
# MOSEI has 6 labels: happiness, sadness, anger, surprise, disgust, fear
MOSEI_TO_OURS = {
    "happiness": ["happiness", "joy"],
    "sadness":   ["sadness", "grief"],
    "anger":     ["anger", "annoyance", "disapproval"],
    "surprise":  ["surprise"],
    "disgust":   ["disgust", "disapproval"],
    "fear":      ["fear", "nervousness"],
}

def mosei_labels_to_multihot(mosei_dict):
    """
    Convert MOSEI {emotion: intensity_float} → 28-dim multi-hot.
    Threshold: intensity > 0 counts as present.
    """
    import numpy as np
    vec = np.zeros(NUM_CLASSES, dtype=np.float32)
    for mosei_emotion, intensity in mosei_dict.items():
        if intensity > 0 and mosei_emotion in MOSEI_TO_OURS:
            for our_label in MOSEI_TO_OURS[mosei_emotion]:
                if our_label in EMOTION2IDX:
                    vec[EMOTION2IDX[our_label]] = 1.0
    return vec

# ── Mental health clusters ────────────────────────────────────────────────────
CLUSTERS = {
    "positive":  {"admiration","amusement","approval","caring","excitement",
                  "gratitude","happiness","joy","love","optimism","pride","relief"},
    "negative":  {"anger","annoyance","disappointment","disapproval","disgust",
                  "embarrassment","grief","remorse","sadness"},
    "fear":      {"fear","nervousness"},
    "cognitive": {"confusion","curiosity","realization","surprise"},
    "desire":    {"desire"},
}

def get_cluster(emotion: str) -> str:
    for cluster, members in CLUSTERS.items():
        if emotion in members:
            return cluster
    return "neutral"
