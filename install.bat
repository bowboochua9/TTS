@echo off
REM Vietnamese TTS - Auto Installation Script for Windows
REM =========================================================

echo ========================================
echo Vietnamese TTS - Auto Installer
echo ========================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.10 or higher from https://www.python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Found Python %PYTHON_VERSION%

REM Check Node.js installation
echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed!
    echo Please install Node.js 18 or higher from https://nodejs.org
    pause
    exit /b 1
)

for /f "tokens=1" %%i in ('node --version 2^>^&1') do set NODE_VERSION=%%i
echo [OK] Found Node.js %NODE_VERSION%

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm is not installed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Step 1: Setting up Python environment
echo ========================================

REM Create virtual environment
if not exist ".venv" (
    echo Creating Python virtual environment...
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [WARN] Virtual environment already exists
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install Python dependencies
echo Installing Python dependencies...
echo This may take several minutes...
pip install -r requirements.txt

echo [OK] Python dependencies installed

echo.
echo ========================================
echo Step 2: Downloading TTS models
echo ========================================

REM Create models directory if not exists
if not exist "models\piper" mkdir models\piper

REM Download Piper models
echo Downloading Piper Vietnamese voices...
if not exist "models\piper\vi_VN-vais1000-medium.onnx" (
    python -m piper.download_voices --download-dir models/piper vi_VN-vais1000-medium
    echo [OK] Downloaded vi_VN-vais1000-medium
) else (
    echo [WARN] vi_VN-vais1000-medium already exists
)

if not exist "models\piper\vi_VN-25hours_single-low.onnx" (
    python -m piper.download_voices --download-dir models/piper vi_VN-25hours_single-low
    echo [OK] Downloaded vi_VN-25hours_single-low
) else (
    echo [WARN] vi_VN-25hours_single-low already exists
)

echo [OK] TTS models ready

echo.
echo ========================================
echo Step 3: Preparing Backend
echo ========================================

REM Create backend outputs directory
if not exist "backend\outputs" mkdir backend\outputs
echo [OK] Backend outputs directory created

echo.
echo ========================================
echo Step 4: Setting up Frontend
echo ========================================

cd frontend

REM Install Node.js dependencies
echo Installing Node.js dependencies...
npm install

echo [OK] Frontend dependencies installed

REM Build frontend for production
echo Building frontend for production...
npm run build

echo [OK] Frontend built successfully

cd ..

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo To start the application, run:
echo   run.bat
echo.
echo Or manually:
echo   1. Activate venv: .venv\Scripts\activate.bat
echo   2. Backend: cd backend ^&^& python run.py
echo   3. Frontend: cd frontend ^&^& npm run dev
echo.
echo Access the application at:
echo   - Frontend: http://localhost:5173
echo   - Backend API: http://127.0.0.1:8000
echo   - API Docs: http://127.0.0.1:8000/docs
echo.
pause
