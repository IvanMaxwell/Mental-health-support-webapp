# MindEase

This project has 3 services and one launcher script:
- `mindease_backend` (Django API, port 8000)
- `analysis` (EmoSense API, port 8100)
- `mindease_frontend` (Vite app, port 5173)
- `start_all.bat` (starts all 3 in separate windows)

## 1) Download from GitHub

```powershell
git clone <your-repo-url>
cd mindease
```

If you downloaded a ZIP from GitHub, extract it and open PowerShell in the extracted `mindease` folder.

## 2) First-time setup (run once)

### Backend setup

```powershell
cd mindease_backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements\dev.txt
if (-Not (Test-Path .env)) { Copy-Item .env.example .env }
.\venv\Scripts\python.exe manage.py migrate
cd ..
```

Open `mindease_backend\.env` and set at least:
- `SECRET_KEY`
- `GEMINI_API_KEY`

### Analysis service setup

```powershell
cd analysis
python -m venv venv_ml
.\venv_ml\Scripts\python.exe -m pip install -r requirements.txt
cd ..
```

### Frontend setup

```powershell
cd mindease_frontend
npm install
cd ..
```

## 3) Start the full project with the BAT file

From the project root (`mindease`), run:

```powershell
.\start_all.bat
```

This opens 3 command windows and starts all services.

## 4) URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Analysis API docs: http://localhost:8100/docs

## Notes

- Always run `start_all.bat` from the root folder where it exists.
- If a window closes immediately, re-run setup for that service (missing dependencies or missing venv).
