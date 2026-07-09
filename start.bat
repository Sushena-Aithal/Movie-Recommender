@echo off
echo ==============================================
echo  Starting Movie Recommendation Engine
echo ==============================================
echo.

echo [1/2] Activating Python Virtual Environment and Starting Backend API...
start cmd /k "call venv\Scripts\activate.bat && python -m uvicorn api.main:app --host 127.0.0.1 --port 8000"

echo [2/2] Starting React Frontend Server...
start cmd /k "cd frontend && npm run dev"

echo.
echo Both servers are booting up in separate terminal windows!
echo - Frontend: http://localhost:5173
echo - Backend API: http://127.0.0.1:8000
echo.
echo (You can close this window now)
pause >nul
