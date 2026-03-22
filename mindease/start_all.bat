@echo off
echo Starting MindEase services...

echo Starting Django Backend (Port 8000)...
start "Django Backend" cmd /k "cd /d "%~dp0mindease_backend" && call venv\Scripts\activate.bat && python manage.py runserver"

echo Starting EmoSense Microservice (Port 8100)...
start "EmoSense Microservice" cmd /k "cd /d "%~dp0analysis" && call venv_ml\Scripts\activate.bat && python api\server.py"

echo Starting React Frontend (Port 5173)...
start "React Frontend" cmd /k "cd /d "%~dp0mindease_frontend" && npm run dev"

echo All services are starting up in separate windows!
echo - Django Backend: http://localhost:8000
echo - EmoSense API: http://localhost:8100
echo - React Frontend: http://localhost:5173
pause
