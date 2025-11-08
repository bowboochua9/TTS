#!/bin/bash

# Script để chạy frontend React

echo "🚀 Starting Vietnamese TTS Frontend..."
echo ""

# Di chuyển vào thư mục frontend-react
cd "$(dirname "$0")"

# Kiểm tra xem node_modules đã được cài đặt chưa
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    echo ""
fi

# Chạy dev server
echo "✨ Starting development server..."
echo "📍 Server will be available at: http://localhost:5173"
echo ""
npm run dev
