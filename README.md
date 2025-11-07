# Vietnamese Local Text-to-Speech

Dự án chạy trên localhost giúp chuyển văn bản tiếng Việt thành giọng nói tự nhiên bằng các mô hình TTS tối ưu cho CPU (Piper & MMS VITS). Pipeline bám sát hướng dẫn trong tài liệu: chuẩn hóa văn bản → sinh mel/VITS → tổng hợp wave → phục vụ qua FastAPI.

## Thành phần chính

- **Piper** (`vi_VN-vais1000-medium`, `vi_VN-25hours_single-low`): hai giọng nữ miền Bắc tối ưu cho CPU, tốc độ ổn định.
- **MMS VITS** (`facebook/mms-tts-vie`): mô hình VITS của Meta, ngữ điệu tự nhiên, chạy được trên CPU.
- **Text pre-processing**: thay thế số, ngày tháng, chia đoạn tối đa ~280 ký tự để giữ nhịp đọc.
- **FastAPI + Jinja**: giao diện web đơn giản chạy tại `http://127.0.0.1:8000`.

## Chuẩn bị môi trường

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process RemoteSigned   # nếu PowerShell chặn script
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Tải mô hình Piper

```powershell
python -m piper.download_voices --download-dir models/piper ^
	vi_VN-vais1000-medium vi_VN-25hours_single-low
```

Giọng `facebook/mms-tts-vie` được tải từ Hugging Face ở lần đầu sử dụng (khoảng vài trăm MB vào thư mục cache dung chung `C:\Users\<user>\.cache\huggingface`).

## Chạy ứng dụng

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Nếu cổng 8000 bận, chọn cổng khác (ví dụ `--port 8080`).

Sau khi khởi động, mở trình duyệt và truy cập `http://127.0.0.1:8000`. Chọn giọng đọc trong danh sách, nhập văn bản (lên tới ~9.000 từ), điều chỉnh các tham số và nhấn **Tổng hợp giọng nói** để tải file WAV.

Ngay dưới form, bảng **Diễn giải pipeline** sẽ hiển thị văn bản đã chuẩn hóa và từng đoạn sau khi tách, giúp bạn kiểm tra dữ liệu trung gian trước bước tổng hợp.

> Lưu ý: các tham số `length_scale`, `noise_scale`, `noise_w_scale` chỉ áp dụng cho giọng **Piper**. Khi dùng mô hình **MMS VITS** chúng sẽ bị bỏ qua, chỉ còn `volume`.

## Tùy chỉnh

- `app/text_processing.py`: cấu hình số ký tự mỗi đoạn (`max_chars_per_segment`) và logic chuẩn hóa văn bản.
- `app/synthesizer.py`: điều chỉnh tham số mặc định của Piper (`length_scale`, `noise_scale`, `noise_w_scale`, `volume`).

## Gợi ý vận hành dài hạn

- Văn bản dài nên xử lý theo từng chương/đoạn để tránh dùng RAM quá lớn.
- Với giọng VITS, nếu muốn thêm độ “ấm”, có thể hậu xử lý bằng EQ/compressor nhẹ (`ffmpeg`, `librosa`).
- Để xuất MP3, bổ sung hậu xử lý bằng `pydub` hoặc `ffmpeg` sau khi nhận file WAV.
