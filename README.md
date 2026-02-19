# SERENOVA - AI Mental Health Companion

Serenova is a comprehensive mental health support platform featuring a trauma-informed AI chatbot, emotion tracking, journaling, and multimodal analysis (text, audio, video).

## 🚀 Quick Start (Windows)

You need two terminal windows to run the application (one for Backend, one for Frontend).

### Terminal 1: Backend (Django API)
1.  Open a terminal in the root folder.
2.  Navigate to the backend:
    ```powershell
    cd backend
    ```
3.  Activate the virtual environment:
    ```powershell
    ..\.venv\Scripts\Activate.ps1
    ```
4.  Run the server:
    ```powershell
    python manage.py runserver
    ```
    *The server will start at `http://127.0.0.1:8000/`*

### Terminal 2: Frontend (Web Interface)
1.  Open a second terminal in the root folder.
2.  Navigate to the frontend:
    ```powershell
    cd frontend
    ```
3.  Start the simple HTTP server:
    ```powershell
    python -m http.server 3000
    ```
    *The frontend will be available at `http://localhost:3000/`*

---

## 🌐 Accessing the Application

Once both servers are running, open your browser and go to:

👉 **[http://localhost:3000/landing.html](http://localhost:3000/landing.html)**

*   **Login/Signup**: Use the buttons on the landing page.
*   **Chat**: Interact with the AI at `/chat.html`.
*   **Analytics**: Analyze emotions (Video/Audio/Text) at `/analyze.html`.

---

## 🛠️ Setup & Installation (First Time Only)

If you are setting this up from scratch:

1.  **Create Virtual Environment:**
    ```powershell
    python -m venv .venv
    ```
2.  **Activate Environment:**
    ```powershell
    .\.venv\Scripts\Activate.ps1
    ```
3.  **Install Dependencies:**
    ```powershell
    cd backend
    pip install -r requirements.txt
    ```
4.  **Apply Database Migrations:**
    ```powershell
    python manage.py migrate
    ```

## ⚠️ Troubleshooting

**"Port already in use"**
If you see an error about port 8000 or 3000 being in use, you might have old processes running.
Run this command to kill python processes:
```powershell
taskkill /F /IM python.exe
```

**"Connection Refused"**
Make sure the Backend is running on `127.0.0.1:8000`. If the frontend cannot connect, check the browser console (F12) for errors.

**"AI Quota Exceeded"**
If the chatbot stops responding, the Gemini API quota might be exhausted. Wait a minute and try again.
