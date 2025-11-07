from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, List

import numpy as np
import torch
import wave

from app.text_processing import TextProcessor
from app.synthesizer import PiperSynthesizer, TransformersSynthesizer, VoiceSettings
from app.voices import DEFAULT_VOICE_ID, VOICE_OPTIONS_BY_ID, VoiceOption
from piper.config import SynthesisConfig


def print_stage_header(title: str) -> None:
    print(f"\n=== {title} ===")


def stage_text_processing(text: str, processor: TextProcessor) -> tuple[str, List[str]]:
    print_stage_header("Stage 1 · Raw Input")
    print(text)

    normalized = processor.normalize(text)
    print_stage_header("Stage 2 · Normalized Text")
    print(normalized)

    segments = processor.split(normalized, pre_normalized=True)
    print_stage_header("Stage 3 · Segmented Utterances")
    if not segments:
        print("(no segments produced)")
    else:
        for idx, segment in enumerate(segments, start=1):
            print(f"[{idx}] {segment} (chars={len(segment)})")
    return normalized, segments


def _ensure_output_path(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def synthesize_with_piper(
    segments: Iterable[str],
    voice: VoiceOption,
    output_path: Path,
    settings: VoiceSettings,
) -> dict[str, float | str]:
    synthesizer = PiperSynthesizer(voice.absolute_model_path)
    params = settings.clamp()
    syn_config = SynthesisConfig(
        length_scale=params.length_scale,
        noise_scale=params.noise_scale,
        noise_w_scale=params.noise_w_scale,
        volume=params.volume,
    )

    output_file = _ensure_output_path(output_path)
    total_samples = 0
    per_segment_durations: List[float] = []

    with wave.open(str(output_file), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(synthesizer.sample_rate)

        for idx, segment in enumerate(segments, start=1):
            segment = segment.strip()
            if not segment:
                continue

            segment_samples = 0
            for chunk in synthesizer.voice.synthesize(segment, syn_config=syn_config):
                samples = np.clip(chunk.audio_float_array, -1.0, 1.0)
                int16_audio = (samples * 32767.0).astype(np.int16)
                segment_samples += int16_audio.size
                wav_file.writeframes(int16_audio.tobytes())

            if segment_samples:
                segment_duration = segment_samples / synthesizer.sample_rate
                per_segment_durations.append(segment_duration)
                total_samples += segment_samples
                print(
                    f"  Piper segment {idx}: {segment_samples} samples (~{segment_duration:.2f}s)"
                )

    if total_samples == 0:
        output_file.unlink(missing_ok=True)
        raise ValueError("No audio generated for Piper voice.")

    total_duration = total_samples / synthesizer.sample_rate
    return {
        "path": str(output_file),
        "duration_seconds": total_duration,
        "sample_rate": float(synthesizer.sample_rate),
        "segment_durations": per_segment_durations,
    }


def synthesize_with_transformers(
    segments: List[str],
    voice: VoiceOption,
    output_path: Path,
    settings: VoiceSettings,
) -> dict[str, float | str]:
    synthesizer = TransformersSynthesizer(voice.model_path)
    params = settings.clamp()

    output_file = _ensure_output_path(output_path)
    total_samples = 0
    per_segment_durations: List[float] = []

    with torch.no_grad():
        with wave.open(str(output_file), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(synthesizer.sample_rate)

            for idx, segment in enumerate(segments, start=1):
                if not segment.strip():
                    continue

                inputs = synthesizer.tokenizer(segment, return_tensors="pt")
                outputs = synthesizer.model(**inputs)
                waveform = outputs.waveform.squeeze().cpu().numpy().astype(np.float32)
                if waveform.ndim == 0:
                    waveform = waveform.reshape(1)

                scaled = np.clip(waveform * params.volume, -1.0, 1.0)
                int16_audio = (scaled * 32767.0).astype(np.int16)
                wav_file.writeframes(int16_audio.tobytes())

                segment_samples = int16_audio.size
                if synthesizer._silence_int16 is not None and idx < len(segments):
                    wav_file.writeframes(synthesizer._silence_int16.tobytes())
                    segment_samples += synthesizer._silence_int16.size

                if segment_samples:
                    segment_duration = segment_samples / synthesizer.sample_rate
                    per_segment_durations.append(segment_duration)
                    total_samples += segment_samples
                    print(
                        f"  VITS segment {idx}: {segment_samples} samples (~{segment_duration:.2f}s)"
                    )

    if total_samples == 0:
        output_file.unlink(missing_ok=True)
        raise ValueError("No audio generated for transformers voice.")

    total_duration = total_samples / synthesizer.sample_rate
    return {
        "path": str(output_file),
        "duration_seconds": total_duration,
        "sample_rate": float(synthesizer.sample_rate),
        "segment_durations": per_segment_durations,
    }


def stage_synthesis(segments: List[str], voice: VoiceOption, output_path: Path, settings: VoiceSettings) -> None:
    print_stage_header("Stage 4 · Speech Synthesis")
    print(f"Voice: {voice.display_name} ({voice.provider})")
    print(f"Output file: {output_path}")
    print(
        f"Settings: length_scale={settings.length_scale}, noise_scale={settings.noise_scale}, "
        f"noise_w_scale={settings.noise_w_scale}, volume={settings.volume}"
    )

    if voice.provider == "piper":
        metadata = synthesize_with_piper(segments, voice, output_path, settings)
    elif voice.provider == "transformers":
        metadata = synthesize_with_transformers(segments, voice, output_path, settings)
    else:
        raise ValueError(f"Unsupported voice provider: {voice.provider}")

    print_stage_header("Stage 5 · Summary")
    print(
        f"Generated {len(metadata['segment_durations'])} segments in "
        f"{metadata['duration_seconds']:.2f}s (sample rate {metadata['sample_rate']:.0f} Hz)"
    )
    for idx, duration in enumerate(metadata["segment_durations"], start=1):
        print(f"  Segment {idx}: ~{duration:.2f}s")
    print(f"Final audio path: {metadata['path']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect the TTS pipeline by printing intermediate outputs for a sample text.",
    )
    parser.add_argument(
        "--text",
        help="Raw text to synthesize (overrides --text-file).",
    )
    parser.add_argument(
        "--text-file",
        type=Path,
        help="Path to a UTF-8 text file containing the input paragraph.",
    )
    parser.add_argument(
        "--voice",
        default=DEFAULT_VOICE_ID,
        help="Voice identifier (see app/voices.py).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/inspection.wav"),
        help="Where to write the generated WAV file.",
    )
    parser.add_argument("--length-scale", type=float, default=1.0)
    parser.add_argument("--noise-scale", type=float, default=0.667)
    parser.add_argument("--noise-w-scale", type=float, default=0.8)
    parser.add_argument("--volume", type=float, default=1.0)
    return parser.parse_args()


def resolve_text(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.text_file:
        return args.text_file.read_text(encoding="utf-8")
    return (
        "Thời tiết hôm nay rất đẹp, nhiệt độ khoảng 28 độ C, thuận lợi cho các hoạt động ngoài trời. "
        "Hãy uống đủ nước và bảo vệ da khi ra nắng."
    )


def main() -> None:
    args = parse_args()
    text = resolve_text(args)

    voice = VOICE_OPTIONS_BY_ID.get(args.voice)
    if voice is None:
        available = ", ".join(sorted(VOICE_OPTIONS_BY_ID))
        raise SystemExit(f"Voice '{args.voice}' không tồn tại. Các lựa chọn: {available}")

    processor = TextProcessor()
    settings = VoiceSettings(
        length_scale=args.length_scale,
        noise_scale=args.noise_scale,
        noise_w_scale=args.noise_w_scale,
        volume=args.volume,
    )

    _, segments = stage_text_processing(text, processor)

    if not segments:
        raise SystemExit("Không tạo được segment nào từ văn bản đã cho.")

    stage_synthesis(segments, voice, args.output, settings)


if __name__ == "__main__":
    main()
