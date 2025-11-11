# Vietnamese TTS Frontend (React)

🎙️ Giao diện React hiện đại cho hệ thống chuyển văn bản thành giọng nói tiếng Việt

## ✨ Tính năng

- 🎨 **Giao diện đẹp mắt** với Tailwind CSS
- 🎬 **Animations mượt mà** với Framer Motion
- ⚡ **Hiệu năng cao** với Vite
- 🔒 **Type-safe** với TypeScript
- 📱 **Responsive** trên mọi thiết bị
- 🎵 **4 giọng đọc** khác nhau (Piper, MMS VITS, XTTS)
- 🎛️ **Tùy chỉnh chi tiết** (tốc độ, âm lượng, noise...)

## 🚀 Cài đặt

### Yêu cầu

- Node.js >= 18
- npm hoặc yarn

### Các bước cài đặt

1. Di chuyển vào thư mục project:
```bash
cd frontend-react
```

2. Cài đặt dependencies:
```bash
npm install
```

3. Chạy development server:
```bash
npm run dev
```

4. Mở trình duyệt tại `http://localhost:5173`

## 🏗️ Cấu trúc project

```
frontend-react/
├── src/
│   ├── components/          # React components
│   │   ├── AnimatedBackground.tsx
│   │   ├── AudioPlayer.tsx
│   │   ├── ResultDisplay.tsx
│   │   └── TTSForm.tsx
│   ├── hooks/              # Custom hooks
│   │   └── useTTS.ts
│   ├── services/           # API services
│   │   └── tts.service.ts
│   ├── types/              # TypeScript types
│   │   └── index.ts
│   ├── utils/              # Utilities
│   │   └── constants.ts
│   ├── App.tsx             # Main app component
│   ├── main.tsx            # Entry point
│   └── index.css           # Global styles
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🎨 Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Framer Motion** - Animations
- **Axios** - HTTP client
- **React Icons** - Icon library

## 🔧 Scripts

```bash
# Development
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

## 🌐 API Configuration

Backend API mặc định: `http://127.0.0.1:8000/api`

Để thay đổi, sửa file `src/services/tts.service.ts`:

```typescript
const API_BASE_URL = 'http://your-api-url:port/api';
```

## 🎯 Sử dụng

1. Nhập văn bản tiếng Việt vào ô textarea
2. Chọn giọng đọc mong muốn
3. Điều chỉnh các tham số (tốc độ, âm lượng, noise...)
4. Nhấn "Tổng hợp & Phân tích"
5. Nghe kết quả và xem phân tích chi tiết

## 🎨 Animations

Project sử dụng nhiều animation effects:

- **Floating orbs** - Background động
- **Fade in/out** - Hiển thị mượt mà
- **Scale & hover** - Interactive elements
- **Slide animations** - Chuyển đổi trang
- **Gradient animations** - Text effects
- **Loading animations** - Trạng thái xử lý

## 📦 Dependencies chính

```json
{
  "react": "^18.3.1",
  "framer-motion": "^11.x",
  "axios": "^1.x",
  "react-icons": "^5.x",
  "tailwindcss": "^3.x"
}
```

## 🤝 So sánh với frontend cũ

### Frontend cũ (HTML/HTMX)
- ✅ Nhẹ, đơn giản
- ❌ Ít animation
- ❌ Khó mở rộng

### Frontend mới (React)
- ✅ Nhiều animation đẹp mắt
- ✅ Component-based architecture
- ✅ Type-safe với TypeScript
- ✅ Dễ maintain và scale
- ✅ Trải nghiệm người dùng tốt hơn

## 📝 License

MIT License

## 👨‍💻 Author

Vietnamese TTS Team

---

Made with ❤️ using React + Vite + TypeScript
