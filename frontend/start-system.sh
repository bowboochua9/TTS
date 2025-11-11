#!/bin/bash

echo "=================================="
echo "HỆ THỐNG TTS - QUÂN ĐỘI NHÂN DÂN VIỆT NAM"
echo "VIETNAMESE TTS SYSTEM"
echo "=================================="
echo ""
echo "Đang khởi động hệ thống..."
echo ""

# Kiểm tra backend
echo "[1/3] Kiểm tra backend..."
if ! curl -s http://127.0.0.1:8000 > /dev/null; then
    echo "⚠️  CẢNH BÁO: Backend chưa chạy!"
    echo "    Vui lòng khởi động backend trước:"
    echo "    cd backend && python run.py"
    echo ""
fi

# Khởi động frontend
echo "[2/3] Khởi động frontend React..."
cd "$(dirname "$0")"

if [ ! -d "node_modules" ]; then
    echo "    Đang cài đặt dependencies..."
    npm install
fi

echo "[3/3] Khởi chạy development server..."
echo ""
echo "✅ Hệ thống sẽ chạy tại: http://localhost:5173"
echo "✅ Backend API: http://127.0.0.1:8000"
echo ""
echo "Nhấn Ctrl+C để dừng server"
echo "=================================="
echo ""

npm run dev
