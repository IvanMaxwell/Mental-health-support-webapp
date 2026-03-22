# MindEase — Full Setup Guide

You are setting up the MindEase mental health platform. This is a multi-service project with three components that must all run simultaneously:

- **Django backend** (port 8000) — REST API, auth, data storage
- **EmoSense microservice** (port 8100) — your emotion analysis model
- **React frontend** (port 3000 or 5173) — your friend's UI code

---

## Prerequisites

Before starting, ensure you have:

- Python 3.10+
- Node.js 18+ (for React frontend)
- Git
- A new Gemini API key from https://aistudio.google.com (the old key in app.py is compromised — do not use it)

---

## Step 1 — Clone and structure your project

Your project should sit in one parent folder like this:

```
mindease/
├── mindease_backend/     ← Django (this scaffold)
├── analysis/             ← Your EmoSense model
└── mindease_frontend/    ← Your friend's React code (future)
```

---

## Step 2 — Set up the Django backend

### 2a. Create a virtual environment

```bash
cd mindease_backend
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 2b. Install dependencies

```bash
pip install -r requirements/dev.txt
```

### 2c. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in:

```
SECRET_KEY=<generate one at https://djecrety.ir>
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
GEMINI_API_KEY=<your NEW Gemini API key>
EMOSENSE_BASE_URL=http://localhost:8100
EMOSENSE_TIMEOUT=15
```

> ⚠️ Never commit `.env` to git. It is already in `.gitignore`.

### 2d. Run migrations and create admin user

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 2e. Start Django

```bash
python manage.py runserver
# Running at http://localhost:8000
# Admin panel at http://localhost:8000/admin
```

---

## Step 3 — Set up EmoSense (your emotion model)

EmoSense runs as a completely separate process. Open a new terminal.

```bash
cd analysis

# Create its own virtual environment (important — ML deps conflict with Django)
python -m venv venv_ml
source venv_ml/bin/activate     # Mac/Linux
# venv_ml\Scripts\activate      # Windows

pip install -r requirements.txt
```

### Download model weights

The model expects a `.pkl` file. Place it at the path defined in `configs/config.yaml`. If the config auto-downloads weights, just run the server and it will handle it.

```bash
python api/server.py
# Running at http://localhost:8100
# API docs at http://localhost:8100/docs
```

### Verify EmoSense is working

```bash
curl -X POST http://localhost:8100/analyze/text \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel really anxious today", "top_k": 5}'
```

Expected response shape:
```json
{
  "emotions": ["anxiety"],
  "dominant": "negative",
  "crisis": false,
  "tone": "empathetic_gentle",
  "top": [{"emotion": "anxiety", "score": 0.82}]
}
```

---

## Step 4 — Verify the full stack is connected

With both Django (:8000) and EmoSense (:8100) running, test the chat endpoint:

```bash
# 1. Register a user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "email": "test@test.com", "password": "Test1234!", "password2": "Test1234!"}'

# 2. Login and get JWT token
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "Test1234!"}'
# Copy the "access" token from the response

# 3. Send a chat message (replace YOUR_TOKEN)
curl -X POST http://localhost:8000/api/chat/send/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "I have been feeling really overwhelmed lately", "analyze_emotion": true}'
```

A successful response means Django → EmoSense → Gemini → back to you is all working.

---

## Step 5 — Frontend setup (for your friend)

React connects to Django at `http://localhost:8000`. All API calls need the JWT token in the Authorization header.

```bash
cd mindease_frontend
npm install
npm run dev
# Running at http://localhost:5173
```

Tell your friend:
- Base API URL: `http://localhost:8000`
- Auth: `Authorization: Bearer <access_token>` on every request except login/register
- Full API reference: see `mindease_backend/README.md`

---

## Running the full stack (daily dev workflow)

You need **three terminals** running simultaneously:

| Terminal | Command | Port |
|----------|---------|------|
| 1 | `source venv/bin/activate && python manage.py runserver` | 8000 |
| 2 | `source venv_ml/bin/activate && python api/server.py` | 8100 |
| 3 | `npm run dev` (frontend) | 5173 |

---

## Common issues and fixes

**EmoSense times out on first request**
The DistilBERT model loads on the first request (~2–3 seconds). Subsequent requests are ~60ms. This is normal.

**`ModuleNotFoundError: No module named 'apps'`**
Make sure you are running `python manage.py runserver` from inside `mindease_backend/`, not from the parent folder.

**CORS errors in browser**
Check that `CORS_ALLOWED_ORIGINS` in `.env` includes your React dev server URL exactly (e.g., `http://localhost:5173`).

**Gemini returns an auth error**
Your old API key from `app.py` is compromised. Generate a new one at https://aistudio.google.com and update `.env`.

**EmoSense returns `"available": false` in chat responses**
EmoSense is not running or unreachable. Django is designed to fall back gracefully — chat still works, just without emotion analysis. Start the EmoSense server on port 8100.

**Database errors after adding a new model field**
Run `python manage.py makemigrations && python manage.py migrate`.

---

## Settings module reference

Django is configured to use `config.settings.dev` by default. To switch:

```bash
# Development (default)
DJANGO_SETTINGS_MODULE=config.settings.dev python manage.py runserver

# Production
DJANGO_SETTINGS_MODULE=config.settings.prod gunicorn config.wsgi:application
```

---

## What each service owns

| Responsibility | Service |
|---|---|
| User accounts, JWT auth | Django |
| Mood entries, journal, photo storage | Django |
| Conversation history, session management | Django |
| Gemini API calls | Django (via `services/gemini_service.py`) |
| Crisis flag detection and logging | Django (via `services/crisis_handler.py`) |
| Emotion analysis (text/audio/video) | EmoSense microservice |
| UI, routing, state management | React frontend |
