# MindEase — How to Run This Project

You are setting up and running the MindEase mental health platform. This project
has THREE separate services that must all run at the same time in separate
terminals. They have conflicting dependencies so they must NEVER share a
Python virtual environment.

---

## Project Structure

```
mindease/
├── mindease_backend/      ← Django REST API  (Python, port 8000)
├── mindease_frontend/     ← React UI          (Node.js, port 5173)
└── analysis/              ← EmoSense ML model (Python, port 8100)
```

---

## TERMINAL 1 — Django Backend (port 8000)

```bash
cd mindease_backend

# Create and activate venv (do this once)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies (do this once)
pip install -r requirements/dev.txt

# Set up environment (do this once)
cp .env.example .env
# Open .env and fill in:
#   SECRET_KEY=<generate at https://djecrety.ir>
#   GEMINI_API_KEY=<your key from https://aistudio.google.com>
#   Leave everything else as default for local dev

# Run migrations (do this once, and again after any model change)
python manage.py migrate
python manage.py createsuperuser   # optional, for admin panel

# Start server
python manage.py runserver
# → Running at http://localhost:8000
```

---

## TERMINAL 2 — EmoSense Microservice (port 8100)

This is the emotion analysis ML model. It MUST have its own separate venv
because PyTorch and Django's dependencies conflict.

```bash
cd analysis

# Create its own venv (do this once — keep it separate from Django's venv)
python -m venv venv_ml
source venv_ml/bin/activate        # Windows: venv_ml\Scripts\activate

# Install ML dependencies (do this once — this will take a few minutes)
pip install -r requirements.txt

# Place your model weights (.pkl file) at the path defined in configs/config.yaml

# Start the server
python api/server.py
# → Running at http://localhost:8100
# → API docs at http://localhost:8100/docs
```

**First request will be slow (~2–3 seconds)** because DistilBERT loads into
memory. Every request after that is ~60ms. This is normal.

To verify it's working:
```bash
curl -X POST http://localhost:8100/analyze/text \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel really anxious today", "top_k": 5}'
```

---

## TERMINAL 3 — React Frontend (port 5173)

```bash
cd mindease_frontend

# Install Node dependencies (do this once)
npm install

# Start dev server
npm run dev
# → Running at http://localhost:5173
```

The frontend is pre-configured to proxy all `/api` requests to
`http://localhost:8000` via vite.config.js, so no CORS issues in development.

---

## All Three Running — Verify the Full Stack

With all three terminals running, open http://localhost:5173 in your browser.

1. Register a new account
2. Log in — you should land on the Home dashboard
3. Go to Chat and send a message
4. If you see a reply from MindEase, the full chain is working:
   React → Django → EmoSense → Gemini → back to React

---

## Daily Dev Workflow

Every time you come back to work on this:

| Terminal | cd into | activate | run |
|----------|---------|----------|-----|
| 1 | mindease_backend | source venv/bin/activate | python manage.py runserver |
| 2 | analysis | source venv_ml/bin/activate | python api/server.py |
| 3 | mindease_frontend | (none needed) | npm run dev |

---

## Common Errors and Fixes

**`ModuleNotFoundError: No module named 'apps'`**
You are running manage.py from the wrong folder.
Make sure you are inside `mindease_backend/` when running Django commands.

**`torch` or `transformers` import error in Django terminal**
You accidentally installed ML packages into Django's venv.
Create a fresh venv for Django: `rm -rf venv && python -m venv venv`.

**CORS error in browser**
Check `CORS_ALLOWED_ORIGINS` in `mindease_backend/.env` includes `http://localhost:5173`.

**Chat works but emotion data is empty / `"available": false`**
EmoSense (Terminal 2) is not running. Django falls back gracefully.
Start the analysis service and try again.

**`Invalid token` on API calls**
The JWT access token expires after 60 minutes. The refresh flow is not yet
implemented in the frontend — just log out and log back in.

**Gemini returns 401**
Your Gemini API key in `.env` is invalid or expired.
Generate a new one at https://aistudio.google.com and update `GEMINI_API_KEY` in `.env`.

**`django.db.utils.OperationalError` on first run**
You haven't run migrations yet. Run: `python manage.py migrate`

---

## What Each Service Is Responsible For

| Service | Owns | Port |
|---------|------|------|
| Django | Auth, DB, chat sessions, mood/journal/photo data, Gemini calls, crisis handling | 8000 |
| EmoSense | Emotion detection from text/audio/video — ML inference only | 8100 |
| React | UI, routing, rendering — no business logic | 5173 |

The frontend never calls EmoSense directly.
All traffic goes through Django which acts as the gateway.
