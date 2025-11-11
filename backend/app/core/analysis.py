from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf


def _hz_to_mel(f: float) -> float:
    return 2595.0 * math.log10(1.0 + f / 700.0)


def _mel_to_hz(m: float) -> float:
    return 700.0 * (10 ** (m / 2595.0) - 1.0)


def mel_filterbank(sr: int, n_fft: int, n_mels: int = 80, fmin: float = 0.0, fmax: float | None = None):
    if fmax is None:
        fmax = float(sr) / 2.0

    # Compute mel bin edges
    mels = np.linspace(_hz_to_mel(fmin), _hz_to_mel(fmax), n_mels + 2)
    freqs = np.array([_mel_to_hz(m) for m in mels])

    # FFT bin frequencies
    fft_bins = np.linspace(0.0, float(sr) / 2.0, n_fft // 2 + 1)

    fb = np.zeros((n_mels, len(fft_bins)), dtype=np.float32)

    for i in range(n_mels):
        f_left, f_center, f_right = freqs[i], freqs[i + 1], freqs[i + 2]
        # left -> center
        left_slope = (fft_bins - f_left) / (f_center - f_left + 1e-8)
        right_slope = (f_right - fft_bins) / (f_right - f_center + 1e-8)
        fb[i] = np.maximum(0.0, np.minimum(left_slope, right_slope))

    return fb


def compute_mel_spectrogram(wav_path: Path, out_image: Path, n_fft: int = 1024, hop_length: int = 256, n_mels: int = 80) -> Tuple[float, int]:
    """Read WAV from wav_path, compute mel-spectrogram and save a PNG to out_image.

    Returns: (duration_seconds, sample_rate)
    """
    data, sr = sf.read(str(wav_path))
    if data.ndim > 1:
        data = np.mean(data, axis=1)

    duration = float(len(data)) / float(sr)

    # Pre-emphasis (mild)
    pre_emph = 0.97
    data = np.append(data[0], data[1:] - pre_emph * data[:-1])

    # Framing and STFT (numpy implementation)
    window = np.hanning(n_fft)
    frames = []
    for start in range(0, max(1, len(data) - n_fft + 1), hop_length):
        frame = data[start : start + n_fft]
        if len(frame) < n_fft:
            frame = np.pad(frame, (0, n_fft - len(frame)))
        frames.append(frame * window)
    if not frames:
        raise RuntimeError("Audio too short to compute spectrogram")

    stft = np.fft.rfft(np.stack(frames, axis=1), n=n_fft, axis=0)
    power_spec = (np.abs(stft) ** 2).T  # shape (time, freq_bins)

    # Build mel filterbank and project
    fb = mel_filterbank(sr, n_fft, n_mels=n_mels)
    mel_spec = np.dot(power_spec, fb.T)  # (time, n_mels)
    mel_spec = np.maximum(mel_spec, 1e-10)
    log_mel = 10.0 * np.log10(mel_spec)

    # Normalize for plotting
    vmin = np.percentile(log_mel, 5)
    vmax = np.percentile(log_mel, 99)

    # Plot
    out_image.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 3))
    plt.imshow(log_mel.T, aspect="auto", origin="lower", cmap="magma", vmin=vmin, vmax=vmax)
    plt.xlabel("Frame")
    plt.ylabel("Mel bins")
    plt.title("Mel-spectrogram (dB)")
    plt.colorbar(format="%+2.0f dB", fraction=0.025, pad=0.02)
    plt.tight_layout()
    plt.savefig(str(out_image), dpi=150)
    plt.close()

    return (duration, sr)
