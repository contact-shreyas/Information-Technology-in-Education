@echo off
REM EVGG Full Stack Startup Script

echo =====================================
echo EVGG - Full Stack Development Launch
echo =====================================
echo.

REM Start backend in one terminal
echo [1/2] Starting Backend API (Python/FastAPI on port 8000)...
cd /d "D:\Information Technology in Education\evgg\backend"
start cmd /k "cd /d "D:\Information Technology in Education\.venv\Scripts" && python.exe -m uvicorn app.working_app:app --host 127.0.0.1 --port 8000"

echo [1/2] Backend starting in new terminal...
timeout /t 3

REM Start frontend in another terminal
echo [2/2] Starting Frontend (Next.js/React on port 3000)...
cd /d "D:\Information Technology in Education\evgg\frontend"
start cmd /k "cd /d "D:\Information Technology in Education\evgg\frontend" && call pnpm dev"

echo [2/2] Frontend starting in new terminal...
timeout /t 2

echo.
echo =====================================
echo All services launched!
echo =====================================
echo.
echo Backend API:   http://127.0.0.1:8000
echo   - Health:   http://127.0.0.1:8000/health
echo   - Docs:     http://127.0.0.1:8000/docs
echo.
echo Frontend:      http://localhost:3000
echo.
echo Close any terminal window to stop that service.
echo.
pause
