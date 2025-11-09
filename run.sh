#!/bin/bash

# Vietnamese TTS - Auto Run Script for macOS/Linux
# =================================================

set -e  # Exit on error

echo "========================================"
echo "Vietnamese TTS - Starting Application"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}Error: Virtual environment not found!${NC}"
    echo "Please run ./install.sh first"
    exit 1
fi

# Function to kill background processes on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down services...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "Backend stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "Frontend stopped"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

# Activate virtual environment
echo "Activating Python virtual environment..."
source .venv/bin/activate

# Start Backend
echo ""
echo "========================================"
echo "Starting Backend Server..."
echo "========================================"
cd backend
python run.py > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"
echo "  Logs: backend.log"
echo "  URL: http://127.0.0.1:8000"
echo "  API Docs: http://127.0.0.1:8000/docs"

# Wait for backend to start
echo ""
echo "Waiting for backend to be ready..."
sleep 3

# Check if backend is running
if ! ps -p $BACKEND_PID > /dev/null; then
    echo -e "${RED}Error: Backend failed to start!${NC}"
    echo "Check backend.log for details"
    exit 1
fi

# Start Frontend
echo ""
echo "========================================"
echo "Starting Frontend Server..."
echo "========================================"
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"
echo "  Logs: frontend.log"
echo "  URL: http://localhost:5173"

# Wait for frontend to start
sleep 2

# Check if frontend is running
if ! ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${RED}Error: Frontend failed to start!${NC}"
    echo "Check frontend.log for details"
    cleanup
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Application is running!${NC}"
echo "========================================"
echo ""
echo -e "${BLUE}Access the application:${NC}"
echo "  🌐 Frontend: http://localhost:5173"
echo "  🔧 Backend API: http://127.0.0.1:8000"
echo "  📚 API Documentation: http://127.0.0.1:8000/docs"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo ""

# Monitor logs
echo "Monitoring backend logs (Ctrl+C to stop)..."
tail -f backend.log
