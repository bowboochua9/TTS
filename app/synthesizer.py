from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import torch
from piper import PiperVoice
from piper.config import SynthesisConfig
from transformers import VitsModel, VitsTokenizer


@dataclass
class VoiceSettings:
    """Adjustable inference parameters shared across synthesizers."""

    length_scale: float = 1.0
    noise_scale: float = 0.667
    noise_w_scale: float = 0.8
    volume: float = 1.0

    def clamp(self) -> "VoiceSettings":
        """Return a copy with sane parameter bounds."""
        return VoiceSettings(
            length_scale=max(0.5, min(self.length_scale, 2.0)),
            noise_scale=max(0.1, min(self.noise_scale, 1.5)),
            noise_w_scale=max(0.1, min(self.noise_w_scale, 1.5)),
            volume=max(0.2, min(self.volume, 1.5)),
        )


class PiperSynthesizer:
    """Wrapper around a Piper ONNX voice for CPU-friendly synthesis."""

    def __init__(self, model_dir: Path) -> None:
        self.voice_path = self._resolve_voice(model_dir)
        self.config_path = self.voice_path.with_suffix(".onnx.json")
        if not self.config_path.exists():
            raise FileNotFoundError(f"Missing config file: {self.config_path}")

        self.voice = PiperVoice.load(self.voice_path, self.config_path)
        self.sample_rate = self.voice.config.sample_rate

    @staticmethod
    def _resolve_voice(model_dir: Path) -> Path:
        candidates = list(Path(model_dir).glob("*.onnx"))
        if not candidates:
            raise FileNotFoundError(f"No ONNX voice found in {model_dir}")
        if len(candidates) > 1:
            candidates.sort()
        return candidates[0]

    def synthesize_to_file(
        self,
        segments: Iterable[str],
        output_path: Path,
        settings: VoiceSettings | None = None,
    ) -> dict[str, float | str]:
        """Synthesize speech and persist it, returning metadata."""
        params = (settings or VoiceSettings()).clamp()
        synthesis_config = SynthesisConfig(
            length_scale=params.length_scale,
            noise_scale=params.noise_scale,
            noise_w_scale=params.noise_w_scale,
            volume=params.volume,
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        total_samples = 0

        with wave.open(str(output_path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)

            for segment in segments:
                line = segment.strip()
                if not line:
                    continue
                for chunk in self.voice.synthesize(line, syn_config=synthesis_config):
                    samples = np.clip(chunk.audio_float_array, -1.0, 1.0)
                    int16_audio = (samples * 32767.0).astype(np.int16)
                    wav_file.writeframes(int16_audio.tobytes())
                    total_samples += int16_audio.size

        if total_samples == 0:
            output_path.unlink(missing_ok=True)
            raise ValueError("No audio generated from provided text.")

        duration_seconds = float(total_samples) / float(self.sample_rate)
        return {
            "path": str(output_path),
            "duration_seconds": duration_seconds,
            "sample_rate": float(self.sample_rate),
        }


class TransformersSynthesizer:
    """Generate speech using Hugging Face VITS text-to-speech models."""

    def __init__(self, model_id: str, pause_seconds: float = 0.18) -> None:
        self.model_id = model_id
        self.tokenizer = VitsTokenizer.from_pretrained(model_id)
        self.model = VitsModel.from_pretrained(model_id)
        self.model.to("cpu")
        self.model.eval()
        self.sample_rate = int(getattr(self.model.config, "sampling_rate", 16000))
        self.pause_samples = int(self.sample_rate * pause_seconds)
        self._silence_int16 = (
            np.zeros(self.pause_samples, dtype=np.int16) if self.pause_samples > 0 else None
        )

    def synthesize_to_file(
        self,
        segments: Sequence[str],
        output_path: Path,
        settings: VoiceSettings | None = None,
    ) -> dict[str, float | str]:
        params = (settings or VoiceSettings()).clamp()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        segments_list = [seg.strip() for seg in segments if seg.strip()]
        if not segments_list:
            raise ValueError("No valid text provided for synthesis.")

        total_samples = 0

        with torch.no_grad():
            with wave.open(str(output_path), "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(self.sample_rate)

                for idx, text in enumerate(segments_list):
                    inputs = self.tokenizer(text, return_tensors="pt")
                    outputs = self.model(**inputs)
                    waveform = outputs.waveform.squeeze().cpu().numpy().astype(np.float32)
                    if waveform.ndim == 0:
                        waveform = waveform.reshape(1)

                    scaled = np.clip(waveform * params.volume, -1.0, 1.0)
                    int16_audio = (scaled * 32767.0).astype(np.int16)
                    wav_file.writeframes(int16_audio.tobytes())
                    total_samples += int16_audio.size

                    if self._silence_int16 is not None and idx < len(segments_list) - 1:
                        wav_file.writeframes(self._silence_int16.tobytes())
                        total_samples += self._silence_int16.size

        duration_seconds = float(total_samples) / float(self.sample_rate)
        return {
            "path": str(output_path),
            "duration_seconds": duration_seconds,
            "sample_rate": float(self.sample_rate),
        }
