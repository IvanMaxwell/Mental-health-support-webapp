# Implementation Plan - SERENOVA

Based on **SERENOVA_Build_Specification.pdf**, this document outlines the execution plan for the project.

## 0. Prerequisites & Assumptions
**Architecture Decision**: Separation of Concerns.
- `backend/`: Django (Python) - Handles logic, DB, AI, Encryption.
- `frontend/`: React (Vite) - Handles UI, Animations, Vault Logic.

**Assumed Environment**:
- Python 3.10+
- Node.js 18+
- PostgreSQL (Primary DB)
- Redis (For Celery Task Queue & Cache)

## 1. Project Structure
The project will be organized as follows inside `e:\mental health project`:

```
e:\mental health project\
├── backend\                # Django Root
│   ├── serenova\           # Project Config (settings, url, wsgi)
│   ├── apps\               # Modular Apps
│   │   ├── users\          # Auth, JWT, Profile
│   │   ├── chatbot\        # Gemini, History
│   │   ├── journal\        # Encrypted entries
│   │   ├── mood\           # Mood logging
│   │   ├── photo_dump\     # Media management
│   │   ├── emotion_detection\ # Inference models
│   │   ├── emotion_wheel\  # Static wheel data
│   │   ├── dashboard\      # Aggregation
│   │   ├── activity\       # Recommendations
│   │   └── graph\          # Visualization API
│   ├── ai_engine\          # Centralized AI Logic Module
│   ├── encryption\         # Fernet Utils
│   └── media\              # User uploads
├── frontend\               # React App (Vite)
│   ├── src\
│   └── public\
└── implementation_plan.md  # (This file)
```

## 2. Environment Variables (.env)
Required secrets (as per Section 17.1). Create a `.env` in `backend/` with:
```ini
SECRET_KEY=...
DEBUG=True
ALLOWED_HOSTS=...
DATABASE_URL=postgresql://user:pass@localhost:5432/serenova
JWT_SIGNING_KEY=...
GEMINI_API_KEY=...
REDIS_URL=redis://localhost:6379/0
ADMIN_ALERT_EMAIL=...
FEATURE_FLAG_DYNAMIC_UI=False
```

## 3. Implementation Phases

### Phase 1: Foundation (Backend)
1. Initialize Django Project `serenova`.
2. Configure `settings.py` (Apps, Database, REST Framework, SimpleJWT, Celery).
3. Setup `requirements.txt` with: `django`, `djangorestframework`, `simplejwt`, `celery`, `redis`, `google-generativeai`, `transformers`, `torch`, `pydub`, `cryptography`.

### Phase 2: Database & Security (Models)
1. **Users App**: `User` model with `vault_password_hash`.
2. **Journal App**: `JournalEntry` (Fernet Encrypted).
3. **Mood App**: `MoodLog` (Emoji 1-5).
4. **Chat App**: `ChatMessage` (Session, Emotion).
5. **Encryption Module**: Implement Fernet key derivation (server-side helper for sessions).
6. **Migrations**: Apply all schemas.

### Phase 3: AI Engine Implementation
1. **AI Engine Module**: Class `AIEngine` handling Gemini API.
2. **Personalities**: Implement 6 system prompts (Anger, Sad, Happy, Disgust, Fear, Surprise).
3. **Safety Layer**: Input sanitization, Crisis Keyword detection.
4. **Emotion Detection**: Integrate HuggingFace model (`j-hartmann/emotion-english-distilroberta-base`).
5. **Celery Tasks**: Async tasks for emotion inference and drift detection.

### Phase 4: API Development (Endpoints)
Implement all endpoints from **Section 15**:
- Auth: `/api/auth/register/`, `/api/auth/login/`.
- Vault: `/api/vault/unlock/` (Session token logic).
- Journal: `/api/journal/` (CRUD).
- Chatbot: `/api/chatbot/send/`.
- Emotions: `/api/emotion/detect/`.

### Phase 5: Frontend Foundation (React)
1. Initialize Vite project.
2. Setup Routing (`react-router-dom`).
3. Setup Axios with Interceptors (JWT Refresh).
4. Implement Global Styles (Vanilla CSS/CSS Modules).

### Phase 6: Frontend Features (UI)
1. **Auth Pages**: Login/Signup with calm gradient design (Section 3.1).
2. **Chat Interface**: Dark gradient, Bubbles, Personality avatars (Section 4.1).
3. **Mood Tracker**: Emoji scale, Animation (Section 7).
4. **Journal**: Rich text editor, Vault Lock UI (Section 6).
5. **Visualizations**: Mood Graph (Chart.js), Emotion Wheel (SVG).

## 4. Pending Confirmation (PLEASE REPLY)
1. **Folder Structure**: Is the proposed `backend/` and `frontend/` sibling structure acceptable?
2. **Dependencies**: Do you have **PostgreSQL** and **Redis** installed and running?
3. **AI Key**: Do you have a valid `GEMINI_API_KEY` ready?
4. **HTML/CSS**: The spec mentions "Provide HTML/CSS structure as reference". Do you have this, or should I create the standard structure based on the Design Briefs?

Ready to execute Phase 1 on your command.
