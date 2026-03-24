# EmoSense Lite — 28-Class Emotion Service

Lightweight standalone FastAPI service. Runs separately from your Django app.
Your Django app calls it over HTTP.

---

## Structure

```
emosense_lite/
├── api/server.py          ← FastAPI server (run this)
├── model/lite_model.py    ← lightweight model (~15MB)
├── data/
│   ├── emotions.py        ← 28-class taxonomy + dataset mappings
│   └── loaders.py         ← GoEmotions + CMU-MOSEI loaders
├── train.py               ← training script
├── scripts/
│   └── preprocess_mosei.py
├── configs/config.yaml
├── requirements.txt
└── django_client.py       ← copy this into your Django project
```

---

## Step 1 — Install

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

---

## Step 2 — Quick test (no data needed)

```bash
python train.py --mock --epochs 2
```

---

## Step 3 — Download datasets

GoEmotions (auto, ~100MB):
```bash
python -c "from datasets import load_dataset; load_dataset('google-research-datasets/go_emotions', 'simplified')"
```

CMU-MOSEI (~3GB):
```bash
pip install git+https://github.com/CMU-MultiComp-Lab/CMU-MultimodalSDK.git
python scripts/preprocess_mosei.py
```

---

## Step 4 — Train

```bash
python train.py
```

For slow CPU, edit `configs/config.yaml`:
```yaml
batch_size: 8
num_workers: 0     # always 0 on Windows
```

---

## Step 5 — Start the service

```bash
python api/server.py
# Running at http://localhost:8100
# Docs at  http://localhost:8100/docs
```

---

## Step 6 — Connect from Django

Copy `django_client.py` into your Django project, then add to `settings.py`:
```python
EMOSENSE_URL = "http://localhost:8100"
```

Use anywhere in your views:
```python
from django_client import emosense

def chat_view(request):
    message = request.POST.get("message")
    result  = emosense.text(message, context=session_history)

    if result["crisis"]:
        # show crisis resources, alert therapist
        pass

    tone = result["tone"]
    # use tone to adapt your chatbot response:
    # "crisis_support" / "empathetic_gentle" / "reassuring"
    # "warm_celebratory" / "curious_engaged" / "neutral_supportive"
```

---

## API Response

Every endpoint returns:
```json
{
  "emotions":       ["sadness", "fear"],
  "dominant":       "negative",
  "crisis":         false,
  "tone":           "empathetic_gentle",
  "top": [
    {"emotion": "sadness", "score": 0.81},
    {"emotion": "fear",    "score": 0.64}
  ],
  "scores":         {"admiration": 0.02, "sadness": 0.81, ...},
  "gate_weights":   {"audio": 0.0, "video": 0.0, "text": 0.87},
  "processing_ms":  68.2
}
```

---

## 28 Emotions

admiration, amusement, anger, annoyance, approval, caring,
confusion, curiosity, desire, disappointment, disapproval,
disgust, embarrassment, excitement, fear, gratitude, grief,
happiness, joy, love, nervousness, optimism, pride,
realization, relief, remorse, sadness, surprise
