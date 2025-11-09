# Hướng dẫn sử dụng Vietnamese TTS Frontend

## 📋 Mục lục

1. [Giới thiệu](#giới-thiệu)
2. [Cài đặt](#cài-đặt)
3. [Chạy ứng dụng](#chạy-ứng-dụng)
4. [Sử dụng](#sử-dụng)
5. [Tính năng](#tính-năng)
6. [Xử lý lỗi](#xử-lý-lỗi)

## 🎯 Giới thiệu

Frontend React này cung cấp giao diện người dùng đẹp mắt và hiện đại cho hệ thống Vietnamese TTS. Được xây dựng với:

- **React 18** + **TypeScript** - Đảm bảo type-safe và hiệu năng cao
- **Vite** - Build tool nhanh chóng
- **Tailwind CSS** - Styling hiện đại
- **Framer Motion** - Animations mượt mà
- **Axios** - HTTP client đáng tin cậy

## ⚙️ Cài đặt

### Bước 1: Cài đặt Node.js

Đảm bảo bạn đã cài đặt Node.js phiên bản 18 trở lên:

```bash
node --version  # Phải >= v18.0.0
```

Nếu chưa có, tải tại: https://nodejs.org/

### Bước 2: Cài đặt dependencies

```bash
cd frontend-react
npm install
```

Lệnh này sẽ cài đặt tất cả các package cần thiết:
- react, react-dom
- framer-motion
- axios
- react-icons
- tailwindcss
- và các dependencies khác

## 🚀 Chạy ứng dụng

### Development Mode

```bash
npm run dev
```

Ứng dụng sẽ chạy tại: `http://localhost:5173`

### Production Build

```bash
npm run build
```

Build files sẽ được tạo trong thư mục `dist/`

### Preview Production Build

```bash
npm run preview
```

## 📖 Sử dụng

### 1. Khởi động Backend

Trước tiên, đảm bảo backend API đang chạy:

```bash
# Từ thư mục gốc của project
cd backend
python run.py
```

Backend sẽ chạy tại: `http://127.0.0.1:8000`

### 2. Khởi động Frontend

```bash
cd frontend-react
npm run dev
```

### 3. Mở trình duyệt

Truy cập: `http://localhost:5173`

### 4. Sử dụng giao diện

#### Nhập văn bản

1. Nhập hoặc dán văn bản tiếng Việt vào ô textarea
2. Số ký tự sẽ được hiển thị ở góc phải

**Ví dụ văn bản:**
```
Xin chào, đây là hệ thống chuyển văn bản thành giọng nói tiếng Việt. 
Hệ thống sử dụng các mô hình TTS hiện đại để tạo giọng nói tự nhiên.
```

#### Chọn giọng đọc

Có 4 tùy chọn:

1. **Piper – VAIS1000** 🎵
   - Giọng nữ miền Bắc
   - Tự nhiên, rõ ràng
   - Hỗ trợ các tham số noise

2. **Piper – 25 hours** 🎵
   - Giọng đơn
   - Chất lượng cao
   - Hỗ trợ các tham số noise

3. **MMS VITS** 🎵
   - Facebook MMS TTS Vietnamese
   - Chất lượng tốt
   - Chỉ hỗ trợ tốc độ và âm lượng

4. **XTTS – Capleaf** 🎵
   - viXTTS
   - Chất lượng rất cao
   - Chỉ hỗ trợ tốc độ và âm lượng

#### Điều chỉnh tham số

##### Tốc độ (0.5 - 2.0)
- **0.5**: Nhanh
- **1.0**: Bình thường (mặc định)
- **2.0**: Chậm

##### Âm lượng (0.2 - 1.5)
- **0.2**: Nhỏ
- **1.0**: Vừa (mặc định)
- **1.5**: To

##### Noise (0.1 - 1.5) - Chỉ cho Piper
- Điều chỉnh độ nhiễu trong giọng nói
- **0.667**: Giá trị mặc định

##### Noise W (0.1 - 1.5) - Chỉ cho Piper
- Điều chỉnh độ rộng của nhiễu
- **0.8**: Giá trị mặc định

#### Tổng hợp giọng nói

1. Nhấn nút **"🔊 Tổng hợp & Phân tích"**
2. Đợi 5-15 giây (tùy độ dài văn bản)
3. Xem loading animation với các chấm nhảy

## ✨ Tính năng

### 🎨 Giao diện đẹp mắt

- **Glass morphism**: Hiệu ứng kính mờ
- **Gradient backgrounds**: Nền gradient động
- **Floating orbs**: Các hình tròn bay lượn
- **Smooth transitions**: Chuyển đổi mượt mà

### 🎬 Animations

- **Fade in/out**: Hiện/ẩn mượt mà
- **Scale effects**: Thu phóng khi hover
- **Slide animations**: Trượt từ nhiều hướng
- **Gradient text**: Text với hiệu ứng gradient động
- **Loading animations**: Spinner và bouncing dots

### 📱 Responsive Design

- **Mobile**: Tối ưu cho điện thoại
- **Tablet**: Layout linh hoạt
- **Desktop**: Tận dụng không gian lớn

### 🎵 Audio Player

- **Native controls**: Sử dụng HTML5 audio
- **Download button**: Tải file WAV
- **Visual feedback**: Icon animation

### 📊 Kết quả chi tiết

1. **Văn bản chuẩn hóa**: Văn bản sau khi xử lý
2. **Các đoạn tách**: Hiển thị từng segment
3. **Phonemes**: Chuyển đổi G2P
4. **Mel-spectrogram**: Biểu đồ phổ âm thanh
5. **Thống kê**: Thời lượng, tần số, số đoạn

## 🔧 Xử lý lỗi

### Backend không chạy

**Lỗi:**
```
Network Error
```

**Giải pháp:**
1. Kiểm tra backend đang chạy: `http://127.0.0.1:8000`
2. Khởi động backend: `cd backend && python run.py`

### Port đã được sử dụng

**Lỗi:**
```
Port 5173 is already in use
```

**Giải pháp:**
1. Đóng ứng dụng khác đang dùng port 5173
2. Hoặc thay đổi port trong `vite.config.ts`:

```typescript
export default defineConfig({
  server: {
    port: 3000, // Port mới
  },
})
```

### Module not found

**Lỗi:**
```
Cannot find module 'xxx'
```

**Giải pháp:**
```bash
rm -rf node_modules package-lock.json
npm install
```

### TypeScript errors

**Lỗi:**
```
Type 'xxx' is not assignable to type 'yyy'
```

**Giải pháp:**
1. Kiểm tra type definitions trong `src/types/`
2. Cập nhật types cho phù hợp
3. Restart TypeScript server trong VS Code: `Cmd+Shift+P` -> "TypeScript: Restart TS Server"

## 🎯 Tips & Tricks

### 1. Tối ưu hiệu năng

- Sử dụng React DevTools để profile
- Lazy load components nếu cần
- Optimize images và assets

### 2. Customize animations

Chỉnh sửa trong `tailwind.config.js`:

```javascript
theme: {
  extend: {
    animation: {
      'your-animation': 'yourKeyframe 2s ease infinite',
    },
    keyframes: {
      yourKeyframe: {
        '0%': { /* styles */ },
        '100%': { /* styles */ },
      },
    },
  },
}
```

### 3. Thay đổi API endpoint

Sửa trong `src/services/tts.service.ts`:

```typescript
const API_BASE_URL = 'http://your-server:port/api';
```

### 4. Thêm giọng mới

Cập nhật `src/utils/constants.ts`:

```typescript
export const VOICE_OPTIONS: VoiceOption[] = [
  // ... existing voices
  {
    id: 'new_voice_id',
    label: 'New Voice',
    description: 'Description',
    emoji: '🎵',
  },
];
```

## 📚 Tài liệu tham khảo

- [React Documentation](https://react.dev)
- [Vite Guide](https://vitejs.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Framer Motion](https://www.framer.com/motion/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

## 🤝 Đóng góp

Mọi đóng góp đều được hoan nghênh! Vui lòng:

1. Fork repository
2. Tạo branch mới: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Tạo Pull Request

## 📞 Hỗ trợ

Nếu gặp vấn đề, vui lòng:

1. Kiểm tra phần [Xử lý lỗi](#xử-lý-lỗi)
2. Tìm kiếm trong Issues
3. Tạo Issue mới với thông tin chi tiết

---

Made with ❤️ by Vietnamese TTS Team
