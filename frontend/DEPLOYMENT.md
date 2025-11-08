# Hướng dẫn triển khai hệ thống TTS - Quân đội Nhân dân Việt Nam

## 📋 Tổng quan

Hệ thống Text-to-Speech (TTS) được thiết kế phục vụ cơ quan quân đội với giao diện formal, chuyên nghiệp và dataflow chính xác.

## 🏗️ Kiến trúc hệ thống

```
TTS System
├── Backend (FastAPI)
│   ├── API Endpoints: /api/synthesize, /api/inspect
│   ├── TTS Engines: Piper, MMS VITS, XTTS
│   └── Output: Audio files + Mel spectrograms
│
└── Frontend (React + TypeScript)
    ├── Input: Text + Voice + Parameters
    ├── Display: Audio Player + Pipeline Analysis
    └── Theme: Formal Military Design
```

## 🔄 Data Flow

### 1. Input Processing
```
User Input (Text) 
  → Validation (Frontend)
  → API Request (Axios)
  → Backend Receive (FastAPI)
```

### 2. Backend Processing
```
Raw Text
  → Text Normalization (normalize numbers, special chars)
  → Segmentation (split by punctuation)
  → G2P Conversion (grapheme to phoneme)
  → TTS Synthesis (generate audio)
  → Mel Spectrogram (visualization)
  → Save to /outputs
```

### 3. Response Structure
```json
{
  "audio_url": "/outputs/filename.wav",
  "mel_url": "/outputs/filename.mel.png",
  "segments": 5,
  "normalized_text": "Processed text",
  "segments_texts": ["Segment 1", "Segment 2", ...],
  "phonemes": "p h o n e m e s",
  "duration_seconds": 12.5,
  "sample_rate": 22050,
  "voice_id": "piper_vi_vais1000",
  "voice_label": "Piper – VAIS1000"
}
```

### 4. Frontend Display
```
Response Data
  → Audio Player (play/download)
  → Pipeline Visualization
    ├── Step 1: Normalized Text
    ├── Step 2: Segments
    ├── Step 3: Phonemes (G2P)
    └── Step 4: Mel Spectrogram
  → Statistics Summary
```

## 🚀 Triển khai

### Bước 1: Chuẩn bị môi trường

#### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# hoặc .venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

#### Frontend
```bash
cd frontend-react
npm install
```

### Bước 2: Cấu hình

#### Backend Configuration
File: `backend/app/__init__.py`
- Port: 8000
- Host: 127.0.0.1
- CORS: Enabled for frontend

#### Frontend Configuration
File: `frontend-react/src/services/tts.service.ts`
```typescript
const API_BASE_URL = 'http://127.0.0.1:8000/api';
```

### Bước 3: Chạy hệ thống

#### Terminal 1: Backend
```bash
cd backend
python run.py
```
Server sẽ chạy tại: http://127.0.0.1:8000

#### Terminal 2: Frontend
```bash
cd frontend-react
npm run dev
```
Giao diện sẽ chạy tại: http://localhost:5173

## 📊 API Endpoints

### 1. POST /api/synthesize
Tổng hợp giọng nói cơ bản (không có phân tích pipeline).

**Request:**
```json
{
  "text": "Văn bản tiếng Việt",
  "voice_id": "piper_vi_vais1000",
  "length_scale": 1.0,
  "noise_scale": 0.667,
  "noise_w_scale": 0.8,
  "volume": 1.0
}
```

**Response:**
```json
{
  "audio_url": "/outputs/file.wav",
  "segments": 3,
  "normalized_text": "...",
  "segments_texts": ["..."],
  "duration_seconds": 10.5,
  "sample_rate": 22050,
  "voice_id": "...",
  "voice_label": "..."
}
```

### 2. POST /api/inspect
Tổng hợp giọng nói + phân tích pipeline đầy đủ.

**Request:** (Giống `/api/synthesize`)

**Response:** (Bao gồm thêm)
```json
{
  ...(all from synthesize),
  "mel_url": "/outputs/file.mel.png",
  "phonemes": "p h o n e m e representation"
}
```

## 🎨 Thiết kế Formal

### Màu sắc chủ đạo
- **Primary:** #1e3a8a (Navy Blue) - Quân đội
- **Accent:** #fbbf24 (Gold/Yellow) - Vinh quang
- **Success:** #10b981 (Green)
- **Error:** #dc2626 (Red)
- **Background:** #f5f5f5 (Light Gray)

### Typography
- **Font:** Arial, Helvetica (Professional)
- **Headings:** Bold, UPPERCASE, Tracking-wide
- **Body:** Regular, Font-mono for technical content

### Components
1. **Header:** Navy blue với logo sao đỏ
2. **Forms:** Border rõ ràng, số thứ tự, label formal
3. **Buttons:** Rectangular, uppercase, bold
4. **Cards:** White background, dark borders, no rounded corners
5. **Data Display:** Table-like structure, monospace font

## 🔒 Bảo mật

### Hiện tại
- CORS enabled (development)
- No authentication
- Local network only

### Khuyến nghị cho production
1. **Authentication:** Implement JWT hoặc OAuth2
2. **Authorization:** Role-based access control
3. **HTTPS:** SSL/TLS encryption
4. **Rate Limiting:** Prevent abuse
5. **Input Validation:** Sanitize all inputs
6. **Audit Logging:** Track all operations

## 📝 Giọng đọc hỗ trợ

### 1. Piper VAIS1000
- Provider: Piper
- Language: Vietnamese
- Gender: Female (Nữ)
- Region: Northern Vietnam (Miền Bắc)
- Parameters: Full support (speed, noise, noise_w, volume)

### 2. Piper 25 hours
- Provider: Piper
- Language: Vietnamese
- Type: Single speaker
- Parameters: Full support

### 3. MMS VITS (Facebook)
- Provider: Transformers
- Model: facebook/mms-tts-vie
- Parameters: Speed, Volume only

### 4. XTTS (Capleaf)
- Provider: XTTS
- Model: capleaf/viXTTS
- Quality: Highest
- Parameters: Speed, Volume only

## 🛠️ Xử lý lỗi

### Backend không chạy
```bash
# Check port
lsof -i :8000

# Kill existing process
kill -9 <PID>

# Restart
cd backend && python run.py
```

### Frontend không kết nối
1. Kiểm tra backend đang chạy: http://127.0.0.1:8000
2. Kiểm tra CORS configuration
3. Check browser console for errors

### Model không load được
1. Verify model files trong `/models/piper/`
2. Check file permissions
3. Ensure sufficient disk space

## 📈 Performance

### Typical Processing Time
- Short text (< 50 words): 2-5 seconds
- Medium text (50-200 words): 5-10 seconds
- Long text (> 200 words): 10-15 seconds

### Optimization Tips
1. Use caching for frequent requests
2. Implement queue system for multiple users
3. Consider GPU acceleration for TTS models
4. Use CDN for static assets

## 📞 Hỗ trợ

### Log Files
- Backend: Check terminal output
- Frontend: Browser DevTools Console

### Debug Mode
```bash
# Backend verbose logging
python run.py --log-level DEBUG

# Frontend development mode
npm run dev
```

## 📚 Tài liệu tham khảo

- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Piper TTS: https://github.com/rhasspy/piper
- MMS: https://huggingface.co/facebook/mms-tts-vie
- XTTS: https://github.com/coqui-ai/TTS

---

**Phân loại:** NỘI BỘ - SỬ DỤNG TRONG QUÂN ĐỘI  
**Ngày:** November 2025  
**Đơn vị:** Bộ Quốc Phòng - Công nghệ Thông tin
