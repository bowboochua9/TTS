@echo off
REM Vietnamese TTS - Auto Run Script for Windows
REM =================================================

echo ========================================
echo Vietnamese TTS - Starting Application
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo [ERROR] Virtual environment not found!
    echo Please run install.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating Python virtual environment...
call .venv\Scripts\activate.bat

REM Start Backend
echo.
echo ========================================
echo Starting Backend Server...
echo ========================================
start "TTS Backend" /MIN cmd /c "cd backend && python run.py > ..\backend.log 2>&1"

echo [OK] Backend started
echo   Logs: backend.log
echo   URL: http://127.0.0.1:8000
echo   API Docs: http://127.0.0.1:8000/docs

REM Wait for backend to start
echo.
echo Waiting for backend to be ready...
timeout /t 5 /nobreak > nul

REM Start Frontend
echo.
echo ========================================
echo Starting Frontend Server...
echo ========================================
start "TTS Frontend" /MIN cmd /c "cd frontend && npm run dev > ..\frontend.log 2>&1"

echo [OK] Frontend started
echo   Logs: frontend.log
echo   URL: http://localhost:5173

REM Wait for frontend to start
timeout /t 3 /nobreak > nul

echo.
echo ========================================
echo Application is running!
echo ========================================
echo.
echo Access the application:
echo   Frontend: http://localhost:5173
echo   Backend API: http://127.0.0.1:8000
echo   API Documentation: http://127.0.0.1:8000/docs
echo.
echo Backend and Frontend are running in separate windows.
echo Close those windows to stop the services.
echo.
echo Opening frontend in browser...
timeout /t 2 /nobreak > nul
start http://localhost:5173

echo.
echo Press any key to exit this window (services will continue running)...
pause > nul
