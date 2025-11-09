from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import torch
import torchaudio
import soundfile as sf
from piper import PiperVoice
from piper.config import SynthesisConfig
from transformers import VitsModel, VitsTokenizer

# XTTS optional imports (lazy-friendly)
try:
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
except Exception:  # pragma: no cover - optional dependency
    XttsConfig = None  # type: ignore
    Xtts = None  # type: ignore


def _patch_torchaudio_load() -> None:
    """Ensure torchaudio.load falls back to soundfile when torchcodec is unavailable."""

    if getattr(torchaudio, "_xtts_safe_load", False):
        return

    original_load = torchaudio.load

    def safe_load(path: str | Path, *args, **kwargs):  # type: ignore[override]
        try:
            return original_load(path, *args, **kwargs)
        except (RuntimeError, ImportError) as exc:
            message = str(exc)
            if "libtorchcodec" not in message and "torchcodec" not in message:
                raise
            audio, sr = sf.read(str(path), dtype="float32", always_2d=True)
            # convert to (channels, samples) for torchaudio compatibility
            audio = np.transpose(audio)
            tensor = torch.from_numpy(audio)
            return tensor, sr

    torchaudio.load = safe_load  # type: ignore[assignment]
    torchaudio._xtts_safe_load = True  # type: ignore[attr-defined]


_patch_torchaudio_load()


@dataclass
class VoiceSettings:
    """Adjustable inference parameters shared across synthesizers."""

    length_scale: float = 1.0
    noise_scale: float = 0.65
    noise_w_scale: float = 1.5
    volume: float = 1.0
    temperature: float = 0.3
    top_p: float = 0.85
    top_k: int = 30
    repetition_penalty: float = 10.0
    speech_rate: float = 1.0

    def clamp(self) -> "VoiceSettings":
        """Return a copy with sane parameter bounds."""
        return VoiceSettings(
            length_scale=max(0.5, min(self.length_scale, 2.0)),
            noise_scale=max(0.1, min(self.noise_scale, 1.5)),
            noise_w_scale=max(0.1, min(self.noise_w_scale, 1.5)),
            volume=max(0.2, min(self.volume, 1.5)),
            temperature=max(0.05, min(self.temperature, 1.5)),
            top_p=max(0.05, min(self.top_p, 1.0)),
            top_k=int(max(1, min(self.top_k, 200))),
            repetition_penalty=max(1.0, min(self.repetition_penalty, 20.0)),
            speech_rate=max(0.5, min(self.speech_rate, 1.5)),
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


class XTTSSynthesizer:
    """Use the capleaf/viXTTS model (XTTS) stored locally under a snapshot folder.

    This synthesizer expects a small directory containing XTTS's `config.json`,
    model checkpoint files, and a reference audio file used to compute conditioning latents.
    """

    def __init__(self, model_dir: Path, reference_audio_path: Path | None = None) -> None:
        if Xtts is None or XttsConfig is None:
            raise FileNotFoundError(
                "XTTS dependencies not available: ensure 'TTS' package is installed"
            )

        cfg_path = Path(model_dir) / "config.json"
        if not cfg_path.exists():
            raise FileNotFoundError(f"Missing XTTS config.json at: {cfg_path}")

        # load config and model
        config = XttsConfig()
        config.load_json(str(cfg_path))
        self.model = Xtts.init_from_config(config)
        self.model.load_checkpoint(config, checkpoint_dir=str(model_dir))
        self.model.eval()
        if torch.cuda.is_available():
            self.model.cuda()

        # Use provided reference audio path or fall back to default
        if reference_audio_path is None:
            reference_audio_path = Path(model_dir) / "samples" / "nam-cham.wav"
        
        sample_ref = reference_audio_path
        if not sample_ref.exists():
            raise FileNotFoundError(f"XTTS reference sample not found: {sample_ref}")

        self.gpt_cond_latent, self.speaker_embedding = self.model.get_conditioning_latents(
            audio_path=str(sample_ref),
            gpt_cond_len=self.model.config.gpt_cond_len,
            max_ref_length=self.model.config.max_ref_len,
            sound_norm_refs=self.model.config.sound_norm_refs,
        )

        # sample rate fallback
        self.sample_rate = int(getattr(self.model.config, "sampling_rate", getattr(self.model.config, "sample_rate", 24000)))
        
        # Store the target language for this model (Vietnamese for capleaf/viXTTS)
        # The model supports Vietnamese but we'll use 'en' as the tokenizer language
        # since the capleaf/viXTTS has been trained to handle Vietnamese text with the 'en' tokenizer
        self.language = "vi"  # Use 'en' tokenizer even for Vietnamese text

    def synthesize_to_file(self, segments, output_path: Path, settings: VoiceSettings | None = None) -> dict[str, float | str]:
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
                    out = self.model.inference(
                        text=text,
                        language=self.language,
                        gpt_cond_latent=self.gpt_cond_latent,
                        speaker_embedding=self.speaker_embedding,
                        temperature=params.temperature,
                        repetition_penalty=params.repetition_penalty,
                        top_k=params.top_k,
                        top_p=params.top_p,
                        speed=params.speech_rate,
                    )

                    wav = out.get("wav") if isinstance(out, dict) else out
                    if wav is None:
                        raise RuntimeError("XTTS inference did not return 'wav' data for a segment")

                    samples = np.asarray(wav, dtype=np.float32)
                    # ensure 1-D
                    if samples.ndim > 1:
                        samples = samples.reshape(-1)

                    samples = np.clip(samples * params.volume, -1.0, 1.0)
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
