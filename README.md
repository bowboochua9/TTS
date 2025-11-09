# Vietnamese Local Text-to-Speech

Ứng dụng FastAPI chạy cục bộ giúp chuyển văn bản tiếng Việt thành giọng nói tự nhiên bằng mô hình **XTTS**. Giao diện web hỗ trợ chuẩn hóa văn bản, xem từng phân đoạn và điều chỉnh tham số tổng hợp trước khi sinh giọng nói.

## Thành phần nổi bật

- **XTTS (capleaf/viXTTS)** – mô hình đa ngôn ngữ với khả năng bắt chước giọng mẫu, đã được đóng gói sẵn trong thư mục `TTS`.
- **Bộ chuẩn hóa văn bản** – xử lý số, ngày tháng, khung giờ, cấp bậc quân đội, đơn vị đo, tiền tệ, mã hiệu, tách câu ~280 ký tự.
- **Giao diện web** – xem, chỉnh sửa văn bản đã chuẩn hóa trước khi phát, tải file WAV và mel-spectrogram.

## Yêu cầu hệ thống

- Python 3.10 trở lên.
- [uv](https://docs.astral.sh/uv/) (trình quản lý môi trường/phụ thuộc). Nếu chưa cài: `pip install uv` hoặc tải binary từ dự án Astral.
- FFmpeg (để XTTS xử lý audio ổn định).
- Git Bash hoặc WSL khi chạy trên Windows (script `run.sh` dùng Bash). PowerShell vẫn dùng được cho các lệnh CLI khác.

## Thiết lập nhanh bằng script

1. Clone repo và mở terminal tại thư mục gốc dự án.
2. Chạy script tạo môi trường, cài dependency và khởi động server:

	 ```bash
	 bash run.sh
	 ```

	 - Biến `PYTHON_VERSION` có thể override, ví dụ `PYTHON_VERSION=3.11 bash run.sh`.
	 - Script tự tạo `.venv/`, cài dự án `TTS` ở chế độ editable (phục vụ XTTS) và các phụ thuộc từ `requirements.txt`.

3. Truy cập `http://127.0.0.1:8000` để mở giao diện.

Nếu muốn tự quản lý môi trường, thực hiện:

```bash
uv venv --python 3.10
source .venv/bin/activate   # Windows: source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -e TTS
python -m pip install -r requirements.txt
python -m pip install -e .
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Chuẩn bị mô hình

- **XTTS**: thư mục snapshot cần có `config.json`, checkpoint và các file tham chiếu. Đặt thư mục vào `model/` (hoặc đường dẫn khác và chỉnh sửa trong `app/voices.py`). Mỗi giọng XTTS trong UI liên kết tới một file tham chiếu cụ thể nằm tại `model/samples/*.wav`.

## Sử dụng giao diện web

1. Nhập văn bản gốc ở khung “Văn bản đầu vào”.
2. Nhấn **Chuẩn hóa** để xem kết quả xử lý: các đoạn đã tách, cách đọc số/đơn vị…
3. Có thể chỉnh tay nội dung ở ô “Văn bản sau chuẩn hóa” trước khi tổng hợp.
4. Chọn giọng đọc trong danh sách, điều chỉnh tham số (nhiệt độ, top-p/k, volume...).
5. Nhấn **Tổng hợp giọng nói**. File WAV và mel-spectrogram sẽ xuất hiện ở cuối trang.

Ghi chú:

- XTTS hỗ trợ tham số sampling (`temperature`, `top_p`, `top_k`, `repetition_penalty`) và `speech_rate` để kiểm soát độ tự nhiên.
- Văn bản dài sẽ được chia tự động thành các đoạn <= 280 ký tự để giữ nhịp đọc và hạn chế RAM.

## Gọi API trực tiếp

- `POST /normalize`: body `{ "text": "..." }` → trả về văn bản chuẩn hóa và danh sách đoạn.
- `POST /synthesize`: truyền payload gồm `text`, `voice_id`, các tham số inference. Nếu gửi `normalized_text`, hệ thống dùng nguyên văn đó thay vì tự chuẩn hóa lại.
- `POST /inspect_stages`: chạy toàn bộ pipeline, trả về URL WAV, mel và dữ liệu trung gian (mục đích debug).

## Tùy chỉnh & mở rộng

- `app/text_processing.py`: chỉnh `TextProcessingConfig.max_chars_per_segment`, thêm quy tắc chuẩn hóa mới (ví dụ đơn vị đo, ký hiệu tài liệu quân sự...).
- `app/voices.py`: khai báo thêm giọng, model path, file tham chiếu.
- `app/synthesizer.py`: cập nhật tham số mặc định hoặc thêm backend phát âm mới.
- `static/app.js`: điều chỉnh hành vi UI (ví dụ hiển thị tham số tùy biến theo từng giọng).

## Mẹo vận hành

- Văn bản rất dài nên chia theo chương/phân đoạn để giảm dung lượng RAM và thời gian tải file.
- Có thể hậu xử lý file WAV bằng `ffmpeg` hoặc `pydub` để chuyển sang MP3/OGG.
- Lưu cache model Hugging Face (`transformers`/`TTS`) sang thư mục chung để tái sử dụng trên nhiều máy.
