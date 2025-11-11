from __future__ import annotations

import asyncio
import shutil
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from .synthesizer import (
    PiperSynthesizer,
    TransformersSynthesizer,
    VoiceSettings,
    XTTSSynthesizer,
)
from .text_processing import TextProcessor
from .analysis import compute_mel_spectrogram
from .voices import DEFAULT_VOICE_ID, VOICE_OPTIONS, VOICE_OPTIONS_BY_ID, VoiceOption

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

text_processor = TextProcessor()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Vietnamese Local TTS", version="1.0.0")

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class SynthesisPayload(BaseModel):
    text: str = Field(..., description="Vietnamese text to convert to speech")
    normalized_text: str | None = Field(
        None, description="Optional normalized text reviewed by the user"
    )
    voice_id: str = Field(DEFAULT_VOICE_ID, description="Voice identifier to use")
    temperature: float = Field(0.3, ge=0.05, le=1.5)
    top_p: float = Field(0.85, ge=0.05, le=1.0)
    top_k: int = Field(30, ge=1, le=200)
    repetition_penalty: float = Field(10.0, ge=1.0, le=20.0)
    speech_rate: float = Field(1.0, ge=0.5, le=1.5)
    volume: float = Field(1.0, ge=0.2, le=1.5)


class NormalizePayload(BaseModel):
    text: str = Field(..., description="Raw Vietnamese text to normalize")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> Any:
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "default_temperature": 0.2,
            "default_top_p": 0.45,
            "default_top_k": 10,
            "default_repetition_penalty": 10.0,
            "default_speech_rate": 1.0,
            "default_volume": 1.4,
            "default_voice_id": DEFAULT_VOICE_ID,
            "voices": VOICE_OPTIONS,
        },
    )


def _build_filename(original_text: str) -> str:
    cleaned = " ".join(original_text.strip().split())
    if not cleaned:
        return "tts-output"
    words = cleaned.split()
    slug = "-".join(words[:6]).lower()
    safe = [c for c in slug if c.isalnum() or c in {"-"}]
    slug = "".join(safe) or "tts-output"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{timestamp}-{slug}"


def _reset_output_dir() -> None:
    """Remove previously generated artifacts to keep storage small."""
    if not OUTPUT_DIR.exists():
        return

    for path in OUTPUT_DIR.iterdir():
        try:
            if path.is_file() or path.is_symlink():
                path.unlink(missing_ok=True)
            elif path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
        except Exception:
            continue


@lru_cache(maxsize=None)
def _get_synthesizer(voice: VoiceOption):
    if voice.provider == "piper":
        return PiperSynthesizer(voice.absolute_model_path)
    if voice.provider == "transformers":
        return TransformersSynthesizer(voice.model_path)
    if voice.provider == "xtts":
        return XTTSSynthesizer(
            voice.absolute_model_path,
            reference_audio_path=voice.absolute_reference_path
        )
    raise ValueError(f"Unsupported voice provider: {voice.provider}")


@app.post("/normalize", response_class=JSONResponse)
async def normalize_text(payload: NormalizePayload) -> Any:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input is empty.")

    normalized_text = text_processor.normalize(text)
    segments = text_processor.split(normalized_text, pre_normalized=True)

    return JSONResponse(
        {
            "normalized_text": normalized_text,
            "segments": segments,
            "segments_count": len(segments),
        }
    )


@app.post("/synthesize", response_class=JSONResponse)
async def synthesize(payload: SynthesisPayload) -> Any:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input is empty.")

    voice_option = VOICE_OPTIONS_BY_ID.get(payload.voice_id)
    if voice_option is None:
        raise HTTPException(status_code=400, detail="Voice identifier is not supported.")

    if payload.normalized_text is not None and payload.normalized_text.strip():
        normalized_text = payload.normalized_text.strip()
    else:
        normalized_text = text_processor.normalize(text)

    segments = text_processor.split(normalized_text, pre_normalized=True)
    if not segments:
        raise HTTPException(status_code=400, detail="Unable to derive speech segments from the text.")

    _reset_output_dir()
    filename = f"{_build_filename(text)}.wav"
    output_path = OUTPUT_DIR / filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    settings = VoiceSettings(
        volume=payload.volume,
        temperature=payload.temperature,
        top_p=payload.top_p,
        top_k=payload.top_k,
        repetition_penalty=payload.repetition_penalty,
        speech_rate=payload.speech_rate,
    )

    try:
        synthesizer = _get_synthesizer(voice_option)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive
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
            "temperature": payload.temperature,
            "top_p": payload.top_p,
            "top_k": payload.top_k,
            "repetition_penalty": payload.repetition_penalty,
            "speech_rate": payload.speech_rate,
        }
    )


@app.post("/inspect_stages", response_class=JSONResponse)
async def inspect_stages(payload: SynthesisPayload) -> Any:
    """Run a single request that returns intermediate pipeline outputs:
    - normalized text
    - simple G2P phoneme approximation
    - segments
    - synthesized WAV (audio_url)
    - computed mel-spectrogram image (mel_url)
    NOTE: Mel spectrogram is computed from the generated WAV (acts as a visualization
    of the acoustic output). For true separate acoustic model outputs, a model that
    exposes intermediate features is required.
    """
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text input is empty.")

    voice_option = VOICE_OPTIONS_BY_ID.get(payload.voice_id)
    if voice_option is None:
        raise HTTPException(status_code=400, detail="Voice identifier is not supported.")

    if payload.normalized_text is not None and payload.normalized_text.strip():
        normalized_text = payload.normalized_text.strip()
    else:
        normalized_text = text_processor.normalize(text)

    segments = text_processor.split(normalized_text, pre_normalized=True)
    if not segments:
        raise HTTPException(status_code=400, detail="Unable to derive speech segments from the text.")

    _reset_output_dir()
    filename = f"{_build_filename(text)}.wav"
    output_path = OUTPUT_DIR / filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    settings = VoiceSettings(
        volume=payload.volume,
        temperature=payload.temperature,
        top_p=payload.top_p,
        top_k=payload.top_k,
        repetition_penalty=payload.repetition_penalty,
        speech_rate=payload.speech_rate,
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
    except Exception as exc:
        # Fall back gracefully if plotting fails
        mel_path = None

    # Simple rule-based G2P approximation (informative, not production-grade)
    phonemes = _approximate_g2p(normalized_text)

    return JSONResponse(
        {
            "audio_url": f"/outputs/{filename}",
            "mel_url": f"/outputs/{mel_name}" if mel_path is not None else None,
            "segments": len(segments),
            "normalized_text": normalized_text,
            "segments_texts": segments,
            "phonemes": phonemes,
            "duration_seconds": metadata["duration_seconds"],
            "sample_rate": metadata["sample_rate"],
            "voice_id": voice_option.id,
            "voice_label": voice_option.display_name,
            "temperature": payload.temperature,
            "top_p": payload.top_p,
            "top_k": payload.top_k,
            "repetition_penalty": payload.repetition_penalty,
            "speech_rate": payload.speech_rate,
        }
    )


def _approximate_g2p(text: str) -> str:
    """A tiny, illustrative grapheme-to-phoneme converter for Vietnamese.

    This is intentionally simple and intended for demonstration / visualization
    in the UI. It maps common digraphs and letters to an ASCII-phoneme-like
    representation, not IPA-accurate in all contexts.
    """
    mapping = {
        "ch": "t͡ʃ",
        "ngh": "ŋ",
        "ng": "ŋ",
        "nh": "ɲ",
        "th": "tʰ",
        "ph": "f",
        "kh": "x",
        "gh": "ɣ",
        "tr": "ʈ",
        "gi": "z",
        "d": "z",
        "đ": "ɗ",
    }

    out_tokens = []
    for word in text.split():
        w = word.lower()
        # strip punctuation
        w = ''.join(ch for ch in w if ch.isalpha() or ch in 'ăâêôơư')
        i = 0
        tokens = []
        while i < len(w):
            # try 3-letter matches
            if i + 3 <= len(w) and w[i:i+3] in mapping:
                tokens.append(mapping[w[i:i+3]])
                i += 3
                continue
            if i + 2 <= len(w) and w[i:i+2] in mapping:
                tokens.append(mapping[w[i:i+2]])
                i += 2
                continue
            ch = w[i]
            if ch in 'aeiouyĂăÂâÊêÔôƠơƯưáàảãạấầẩẫậắằẳẵặéèẻẽẹíìỉĩịóòỏõọúùủũụýỳỷỹỵ':
                tokens.append(ch)
            else:
                tokens.append(ch)
            i += 1
        out_tokens.append(' '.join(tokens))
    return ' | '.join(out_tokens)
