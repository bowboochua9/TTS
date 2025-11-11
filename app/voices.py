from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class VoiceOption:
    """Metadata describing an available voice model."""

    id: str
    display_name: str
    provider: str  # "piper" or "transformers" or "xtts"
    model_path: str
    description: str
    reference_audio: str | None = None  # Optional reference audio path for XTTS

    @property
    def absolute_model_path(self) -> Path:
        return BASE_DIR / self.model_path

    @property
    def absolute_reference_path(self) -> Path | None:
        if self.reference_audio:
            return BASE_DIR / self.reference_audio
        return None


VOICE_OPTIONS: List[VoiceOption] = [
    VoiceOption(
        id="xtts_vi_nam_cham",
        display_name="XTTS – Nam chậm rãi",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nam-cham.wav",
        description="Giọng nam nói chậm rãi, rõ ràng. Sử dụng XTTS với file tham chiếu nam-cham.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nu_luu_loat",
        display_name="XTTS – Nữ lưu loát",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nu-luu-loat.wav",
        description="Giọng nữ nói lưu loát, tự nhiên. Sử dụng XTTS với file tham chiếu nu-luu-loat.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nam_nhanh",
        display_name="XTTS – Nam nhanh",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nam-nhanh.wav",
        description="Giọng nam nói nhanh, năng động. Sử dụng XTTS với file tham chiếu nam-nhanh.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nam_truyen_cam",
        display_name="XTTS – Nam truyền cảm",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nam-truyen-cam.wav",
        description="Giọng nam giàu cảm xúc, phù hợp kể chuyện. Sử dụng XTTS với file tham chiếu nam-truyen-cam.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nu_nhe_nhang",
        display_name="XTTS – Nữ nhẹ nhàng",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nu-nhe-nhang.wav",
        description="Giọng nữ nhẹ nhàng, dịu dàng. Sử dụng XTTS với file tham chiếu nu-nhe-nhang.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nu_nhan_nha",
        display_name="XTTS – Nữ nhấn nhá",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nu-nhan-nha.wav",
        description="Giọng nữ rõ ràng, nhấn nhá từng từ. Sử dụng XTTS với file tham chiếu nu-nhan-nha.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nu_cham",
        display_name="XTTS – Nữ chậm rãi",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nu-cham.wav",
        description="Giọng nữ nói chậm, rõ ràng. Sử dụng XTTS với file tham chiếu nu-cham.wav.",
    ),
    VoiceOption(
        id="xtts_vi_nu_calm",
        display_name="XTTS – Nữ điềm tĩnh",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/nu-calm.wav",
        description="Giọng nữ bình tĩnh, êm ái. Sử dụng XTTS với file tham chiếu nu-calm.wav.",
    ),
    VoiceOption(
        id="xtts_vi_final_giong",
        display_name="XTTS – Final giọng",
        provider="xtts",
        model_path="model",
        reference_audio="model/samples/final_giong.wav",
        description="Giọng cuối cùng (final_giong.wav) — sử dụng làm tham chiếu cho XTTS.",
    ),
]

VOICE_OPTIONS_BY_ID: Dict[str, VoiceOption] = {opt.id: opt for opt in VOICE_OPTIONS}
DEFAULT_VOICE_ID = VOICE_OPTIONS[0].id
