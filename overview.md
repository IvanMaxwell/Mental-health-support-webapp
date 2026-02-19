# AI-Powered Mental Health Companion

This is an enterprise-grade mental health support web application designed with a trauma-informed approach. It combines modern AI capabilities with evidence-based therapeutic techniques to provide users with a safe, responsive, and insightful wellness journey.

## 🚀 Core Features

### 1. Trauma-Informed AI Chatbot
- **Specialized Personas**: Dynamically switches between 6 personas (**Ember**, **Luna**, **Sunny**, **River**, **Sage**, **Zara**) based on the user's detected emotional state.
- **Therapeutic Modules**: Integrates **CBT** (Cognitive Behavioral Therapy) and **DBT** (Dialectical Behavior Therapy) techniques into AI responses.
- **Enterprise Safety**: A 3-layer safety protocol including input sanitization, real-time crisis detection (regex-based), and output validation to prevent hallucinations.

### 2. Multimodal Emotion Detection
- **Text Analysis**: Real-time sentiment analysis of chat and journal entries.
- **Voice Analysis**: Analyzes audio recordings for emotional tone.
- **Video Analysis**: Captures webcam frames to detect facial expressions.
- **Accuracy Tracking**: Every analysis provides a confidence score to ensure transparency.

### 3. Comprehensive Wellness Tracking
- **Mood Logging**: A 5-emoji scale to track daily emotional trends with optional photo uploads.
- **Daily Journaling**: A private space for reflection with history management.
- **Activity Logging**: Track daily activities and their impact on your wellbeing.
- **Knowledge Graph**: A visual map connecting your emotions, triggers, and coping mechanisms.

### 4. Enterprise Architecture
- **Backend**: Django & Django REST Framework (DRF) with JWT authentication.
- **AI Engine**: Powered by **Gemini 2.0 Flash** via the `google-genai` SDK.
- **Frontend**: Lightweight, high-performance vanilla HTML, CSS, and JavaScript.
- **Security**: Database-backed sessions, CSRF protection, and CORS management for secure local development.

## 🛠️ Tech Stack
- **Language**: Python (Backend), JavaScript (Frontend)
- **Frameworks**: Django, Django REST Framework
- **AI/ML**: Google Gemini 2.0 Flash, Transformers (HuggingFace)
- **Database**: SQLite (Development)
- **Audio/Video**: Web Speech API, MediaRecorder API, HTML5 Canvas

## 🏃 How to Run

### Backend
1. Navigate to `backend/`
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations: `python manage.py migrate`
4. Start server: `python manage.py runserver 0.0.0.0:8000`

### Frontend
1. Navigate to `frontend/`
2. Start a local server: `python -m http.server 3000`
3. Visit: `http://localhost:3000/landing.html`

## 📂 Project Structure
- `/backend`: Django project files, AI engine logic, and apps.
- `/frontend`: Web assets (HTML, CSS, JS).
- `/tests`: Comprehensive E2E and unit test suites.
- `SERENOVA_Build_Specification.pdf`: Detailed project requirements and architecture.
