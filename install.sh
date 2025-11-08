#!/bin/bash

# Vietnamese TTS - Auto Installation Script for macOS/Linux
# =========================================================

set -e  # Exit on error

echo "========================================"
echo "Vietnamese TTS - Auto Installer"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed!${NC}"
    echo "Please install Python 3.10 or higher from https://www.python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Found Python $PYTHON_VERSION${NC}"

# Check Node.js version
echo "Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}Error: Node.js is not installed!${NC}"
    echo "Please install Node.js 18 or higher from https://nodejs.org"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Found Node.js $NODE_VERSION${NC}"

# Check npm
if ! command -v npm &> /dev/null; then
    echo -e "${RED}Error: npm is not installed!${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo "Step 1: Setting up Python environment"
echo "========================================"

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv .venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install Python dependencies
echo "Installing Python dependencies..."
echo "This may take several minutes..."
pip install -r requirements.txt

echo -e "${GREEN}✓ Python dependencies installed${NC}"

echo ""
echo "========================================"
echo "Step 2: Downloading TTS models"
echo "========================================"

# Create models directory if not exists
mkdir -p models/piper

# Download Piper models
echo "Downloading Piper Vietnamese voices..."
if [ ! -f "models/piper/vi_VN-vais1000-medium.onnx" ]; then
    python -m piper.download_voices --download-dir models/piper vi_VN-vais1000-medium
    echo -e "${GREEN}✓ Downloaded vi_VN-vais1000-medium${NC}"
else
    echo -e "${YELLOW}vi_VN-vais1000-medium already exists${NC}"
fi

if [ ! -f "models/piper/vi_VN-25hours_single-low.onnx" ]; then
    python -m piper.download_voices --download-dir models/piper vi_VN-25hours_single-low
    echo -e "${GREEN}✓ Downloaded vi_VN-25hours_single-low${NC}"
else
    echo -e "${YELLOW}vi_VN-25hours_single-low already exists${NC}"
fi

echo -e "${GREEN}✓ TTS models ready${NC}"

echo ""
echo "========================================"
echo "Step 3: Preparing Backend"
echo "========================================"

# Create backend outputs directory
mkdir -p backend/outputs
echo -e "${GREEN}✓ Backend outputs directory created${NC}"

echo ""
echo "========================================"
echo "Step 4: Setting up Frontend"
echo "========================================"

cd frontend

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
npm install

echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

# Build frontend for production
echo "Building frontend for production..."
npm run build

echo -e "${GREEN}✓ Frontend built successfully${NC}"

cd ..

echo ""
echo "========================================"
echo "✓ Installation Complete!"
echo "========================================"
echo ""
echo "To start the application, run:"
echo -e "${GREEN}  ./run.sh${NC}"
echo ""
echo "Or manually:"
echo "  1. Activate venv: source .venv/bin/activate"
echo "  2. Backend: cd backend && python run.py"
echo "  3. Frontend: cd frontend && npm run dev"
echo ""
echo "Access the application at:"
echo "  - Frontend: http://localhost:5173"
echo "  - Backend API: http://127.0.0.1:8000"
echo "  - API Docs: http://127.0.0.1:8000/docs"
echo ""
