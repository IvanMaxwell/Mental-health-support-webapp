# MindEase Backend

Django + DRF backend for the MindEase mental health platform.

## Quick Start

```bash
cd mindease_backend
cp .env.example .env          # fill in your values
pip install -r requirements/dev.txt
python manage.py migrate
python manage.py runserver    # Django on :8000
```

Start EmoSense separately:
```bash
cd ../analysis
python api/server.py          # EmoSense on :8100
```

---

## Full API Reference (for frontend team)

All endpoints require `Authorization: Bearer <access_token>` except auth routes.

### Auth  `BASE /api/auth/`

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| POST | `/register/` | Create account | ❌ |
| POST | `/login/` | Get JWT tokens | ❌ |
| POST | `/refresh/` | Refresh access token | ❌ |
| GET/PATCH | `/profile/` | Get/update user profile | ✅ |

**Login response:**
```json
{ "access": "eyJ...", "refresh": "eyJ..." }
```

---

### Mood  `BASE /api/mood/`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/entries/` | List mood entries |
| POST | `/entries/` | Log new mood (1–5 score + optional note + photo) |
| GET/PATCH/DELETE | `/entries/<id>/` | Single entry |
| GET | `/graph/?days=30` | Daily avg mood for graph |

**POST /entries/ body:**
```json
{ "mood_score": 4, "note": "Feeling okay today", "photo": <file> }
```

**GET /graph/ response:**
```json
[{ "date": "2024-01-15", "avg_score": 3.5, "entry_count": 2 }]
```

---

### Journal  `BASE /api/journal/`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | List journal entries |
| POST | `/` | Create entry |
| GET/PATCH/DELETE | `/<id>/` | Single entry |

---

### Chat  `BASE /api/chat/`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/sessions/` | List chat sessions |
| POST | `/sessions/` | Create new session |
| GET/DELETE | `/sessions/<id>/` | Session with full message history |
| POST | `/send/` | **Send a message** |

**POST /send/ body:**
```json
{
  "message": "I feel really anxious today",
  "session_id": 1,           // optional — omit to create new session
  "analyze_emotion": true    // optional — runs EmoSense on message
}
```

**Response:**
```json
{
  "response": "That sounds really tough...",
  "session_id": 1,
  "emotion": { "emotions": ["anxiety"], "dominant": "negative", "crisis": false, "tone": "empathetic_gentle", ... },
  "crisis_flagged": false
}
```

> ⚠️ If `crisis_flagged: true`, the response text will already include crisis resources. Display it as-is.

---

### Analysis  `BASE /api/analysis/`

| Method | Path | Description |
|--------|------|-------------|
| POST | `/text/` | Analyze text input |
| POST | `/audio/` | Analyze audio file (multipart) |
| POST | `/video/` | Analyze video frame (base64) |
| POST | `/multimodal/` | All modalities combined |
| GET | `/graph/?days=30&modality=text` | Emotion frequency over time |
| GET | `/calendar/?year=2024&month=1` | Per-day dominant emotion |
| GET | `/history/` | Paginated analysis history |

**POST /text/ body:**
```json
{ "text": "I've been feeling really down lately" }
```

**GET /graph/ response:**
```json
{
  "labels": ["2024-01-01", "2024-01-02"],
  "emotions": {
    "anxiety": [2, 0],
    "joy": [0, 1]
  }
}
```

**GET /calendar/ response:**
```json
{
  "2024-01-01": "joy",
  "2024-01-02": "anxiety"
}
```

---

### Media / Photo Dump  `BASE /api/media/`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/photos/` | List photos |
| POST | `/photos/` | Upload photo (multipart) |
| GET/DELETE | `/photos/<id>/` | Single photo |

---

## Architecture

```
React Frontend (friend's code)
        │  JWT in Authorization header
        ▼
Django DRF :8000
  ├── apps/accounts    JWT auth
  ├── apps/mood        mood log + graph data
  ├── apps/journal     journal entries
  ├── apps/chat        Gemini chatbot
  ├── apps/analysis    EmoSense orchestration
  └── apps/media_vault photo dump
        │
        │  HTTP (sync, ~60ms)
        ▼
EmoSense FastAPI :8100  (your emotion model)
  POST /analyze/text
  POST /analyze/audio
  POST /analyze/frame
  POST /analyze/multimodal
```

## Page → API Mapping (for frontend routing)

| Page | APIs Used |
|------|-----------|
| Login / Signup | `/api/auth/login/`, `/api/auth/register/` |
| Home | `/api/auth/profile/`, `/api/mood/entries/?limit=5` |
| Mood Update | `POST /api/mood/entries/` |
| Mood Graph | `GET /api/mood/graph/` |
| Photo Dump | `GET/POST /api/media/photos/` |
| Chatbot | `POST /api/chat/send/` |
| Journal | `GET/POST /api/journal/` |
| Analysis > Text | `POST /api/analysis/text/` |
| Analysis > Audio | `POST /api/analysis/audio/` |
| Analysis > Video | `POST /api/analysis/video/` |
| Analysis > Graph | `GET /api/analysis/graph/` |
| Analysis > Calendar | `GET /api/analysis/calendar/` |
