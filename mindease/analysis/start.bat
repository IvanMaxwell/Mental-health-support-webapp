@echo off
TITLE EmoSense Multimodal System

echo ===================================================
echo   Starting EmoSense Backend (FastAPI on Port 8100)
echo ===================================================
start "EmoSense API Server" cmd /k "cd /d %~dp0 && venv\Scripts\activate.bat && python api\server.py"

echo ===================================================
echo   Starting React Frontend (Vite on Port 5173)
echo ===================================================
cd /d %~dp0\frontend
npm run dev
