from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

# backend/app/core/voices.py -> go up 3 levels to project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent


@dataclass(frozen=True)
class VoiceOption:
    """Metadata describing an available voice model."""

    id: str
    display_name: str
    provider: str  # "piper" or "transformers"
    model_path: str
    description: str

    @property
    def absolute_model_path(self) -> Path:
        return BASE_DIR / self.model_path


VOICE_OPTIONS: List[VoiceOption] = [
    VoiceOption(
        id="piper_vi_vais1000",
        display_name="Piper – VAIS1000 (nữ miền Bắc)",
        provider="piper",
        model_path="models/piper/vi_VN-vais1000-medium",
        description="Giọng nữ dự án VAIS1000 (~200 giờ), âm sắc sáng, tốc độ đều.",
    ),
    VoiceOption(
        id="piper_vi_25hours",
        display_name="Piper – 25 hours single speaker",
        provider="piper",
        model_path="models/piper/vi_VN-25hours_single-low",
        description="Giọng nữ thu 25 giờ, nhấn nhá rõ hơn nhưng đôi lúc hơi khô.",
    ),
    VoiceOption(
        id="mms_vi_vits",
        display_name="MMS VITS – facebook/mms-tts-vie",
        provider="transformers",
        model_path="facebook/mms-tts-vie",
        description="Mô hình VITS của Meta (sampling rate 16 kHz, âm sắc tự nhiên, dễ biểu cảm).",
    ),
    VoiceOption(
        id="xtts_vi_capleaf",
        display_name="XTTS – capleaf/viXTTS (tham chiếu nam-cham.wav)",
        provider="xtts",
        model_path="model",
        description=(
            "Mô hình XTTS (capleaf/viXTTS). Sử dụng file tham chiếu "
            "`model/samples/nam-cham.wav` để lấy latent conditioning."
        ),
    ),
]

VOICE_OPTIONS_BY_ID: Dict[str, VoiceOption] = {opt.id: opt for opt in VOICE_OPTIONS}
DEFAULT_VOICE_ID = VOICE_OPTIONS[0].id
