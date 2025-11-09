from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from functools import lru_cache

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..core.synthesizer import PiperSynthesizer, TransformersSynthesizer, XTTSSynthesizer, VoiceSettings
from ..core.text_processing import TextProcessor
from ..core.analysis import compute_mel_spectrogram
from ..core.voices import DEFAULT_VOICE_ID, VOICE_OPTIONS_BY_ID, VoiceOption
from ..core.utils import build_filename, approximate_g2p

BASE_DIR = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

router = APIRouter()
text_processor = TextProcessor()

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class SynthesisPayload(BaseModel):
    text: str = Field(..., description="Vietnamese text to convert to speech")
    voice_id: str = Field(DEFAULT_VOICE_ID, description="Voice identifier to use")
    length_scale: float = Field(1.0, ge=0.5, le=2.0)
    noise_scale: float = Field(0.667, ge=0.1, le=1.5)
    noise_w_scale: float = Field(0.8, ge=0.1, le=1.5)
    volume: float = Field(1.0, ge=0.2, le=1.5)


@lru_cache(maxsize=None)
def _get_synthesizer(voice: VoiceOption):
    if voice.provider == "piper":
        return PiperSynthesizer(voice.absolute_model_path)
    if voice.provider == "transformers":
        return TransformersSynthesizer(voice.model_path)
    if voice.provider == "xtts":
        return XTTSSynthesizer(voice.absolute_model_path)
    raise ValueError(f"Unsupported voice provider: {voice.provider}")


@router.post("/synthesize", response_class=JSONResponse)
async def synthesize(payload: SynthesisPayload) -> Any:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input is empty.")

    voice_option = VOICE_OPTIONS_BY_ID.get(payload.voice_id)
    if voice_option is None:
        raise HTTPException(status_code=400, detail="Voice identifier is not supported.")

    normalized_text = text_processor.normalize(text)
    segments = text_processor.split(normalized_text, pre_normalized=True)
    if not segments:
        raise HTTPException(status_code=400, detail="Unable to derive speech segments from the text.")

    filename = build_filename(text)
    output_path = OUTPUT_DIR / filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    settings = VoiceSettings(
        length_scale=payload.length_scale,
        noise_scale=payload.noise_scale,
        noise_w_scale=payload.noise_w_scale,
        volume=payload.volume,
    )

    try:
        synthesizer = _get_synthesizer(voice_option)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load voice '{voice_option.display_name}': {exc}",
        ) from exc

    loop = asyncio.get_running_loop()
    metadata = await loop.run_in_executor(
        None,
        lambda: synthesizer.synthesize_to_file(segments, output_path, settings=settings),
    )

    return JSONResponse(
        {
            "audio_url": f"/outputs/{filename}",
            "segments": len(segments),
            "normalized_text": normalized_text,
            "segments_texts": segments,
            "duration_seconds": metadata["duration_seconds"],
            "sample_rate": metadata["sample_rate"],
            "voice_id": voice_option.id,
            "voice_label": voice_option.display_name,
        }
    )


@router.post("/inspect", response_class=JSONResponse)
async def inspect_stages(payload: SynthesisPayload) -> Any:
    """Run a single request that returns intermediate pipeline outputs."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input is empty.")

    voice_option = VOICE_OPTIONS_BY_ID.get(payload.voice_id)
    if voice_option is None:
        raise HTTPException(status_code=400, detail="Voice identifier is not supported.")

    normalized_text = text_processor.normalize(text)
    segments = text_processor.split(normalized_text, pre_normalized=True)
    if not segments:
        raise HTTPException(status_code=400, detail="Unable to derive speech segments from the text.")

    filename = build_filename(text)
    output_path = OUTPUT_DIR / filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    settings = VoiceSettings(
        length_scale=payload.length_scale,
        noise_scale=payload.noise_scale,
        noise_w_scale=payload.noise_w_scale,
        volume=payload.volume,
    )

    try:
        synthesizer = _get_synthesizer(voice_option)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    loop = asyncio.get_running_loop()
    metadata = await loop.run_in_executor(
        None,
        lambda: synthesizer.synthesize_to_file(segments, output_path, settings=settings),
    )

    # Compute mel spectrogram visualization from generated WAV
    mel_name = filename.replace(".wav", ".mel.png")
    mel_path = OUTPUT_DIR / mel_name
    try:
        mel_duration, mel_sr = await loop.run_in_executor(
            None, lambda: compute_mel_spectrogram(output_path, mel_path)
        )
        mel_url = f"/outputs/{mel_name}"
    except Exception as exc:
        # Fall back gracefully if plotting fails
        mel_url = None

    # Simple rule-based G2P approximation
    phonemes = approximate_g2p(normalized_text)

    return JSONResponse(
        {
            "audio_url": f"/outputs/{filename}",
            "mel_url": mel_url,
            "segments": len(segments),
            "normalized_text": normalized_text,
            "segments_texts": segments,
            "phonemes": phonemes,
            "duration_seconds": metadata["duration_seconds"],
            "sample_rate": metadata["sample_rate"],
            "voice_id": voice_option.id,
            "voice_label": voice_option.display_name,
        }
    )