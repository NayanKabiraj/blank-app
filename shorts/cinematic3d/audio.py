"""Narration helpers (no Blender): level envelope per video frame (lip-sync, beat timing), speech span, and word/sentence times. Works on the WAV the existing TTS already produced."""
from __future__ import annotations

import re
import wave
from pathlib import Path

import numpy as np


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        sr, n, ch, width = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[width]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if width == 1:
        x = (x - 128) / 128
    else:
        x /= float(2 ** (8 * width - 1))
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def envelope(path: Path, fps: int, frames: int, start: float = 0.0, smooth: int = 2) -> list[float]:
    """RMS level per video frame, 0..1 (95th percentile = 1), lightly smoothed. `start` shifts the narration inside the scene."""
    x, sr = read_wav(path)
    out = []
    for f in range(frames):
        t = f / fps - start
        a, b = int(max(0, t) * sr), int(max(0, t + 1.0 / fps) * sr)
        seg = x[a:b] if b > a and a < len(x) else x[0:0]
        out.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    arr = np.array(out)
    hi = np.percentile(arr[arr > 0], 95) if np.any(arr > 0) else 1.0
    arr = np.clip(arr / max(hi, 1e-6), 0, 1)
    if smooth:
        k = np.ones(2 * smooth + 1) / (2 * smooth + 1)
        arr = np.convolve(arr, k, mode="same")
    arr[arr < 0.12] = 0.0
    return [round(float(v), 3) for v in arr]


def speech_span(path: Path, thresh: float = 0.02) -> tuple[float, float]:
    x, sr = read_wav(path)
    idx = np.where(np.abs(x) > thresh)[0]
    return (float(idx[0] / sr), float(idx[-1] / sr)) if len(idx) else (0.0, len(x) / sr)


def duration(path: Path) -> float:
    x, sr = read_wav(path)
    return len(x) / sr


def word_times(text: str, start: float, end: float) -> list[tuple[str, float, float]]:
    """Words spread over [start, end] by length (the same estimate the Paper UI captions use): good to about a word."""
    ws = text.split()
    lens = [len(w) + 1.5 for w in ws]
    tot = sum(lens) or 1
    t, out = start, []
    for w, l in zip(ws, lens):
        d = (end - start) * l / tot
        out.append((w, t, t + d))
        t += d
    return out


def find_phrase_time(text: str, phrase: str, start: float, end: float) -> float:
    """Time at which `phrase` (a few words of the narration) starts being spoken."""
    wt = word_times(text, start, end)
    target = re.sub(r"[^\w ]", "", phrase.lower()).split()
    words = [re.sub(r"[^\w]", "", w.lower()) for w, _, _ in wt]
    for i in range(len(words)):
        if words[i:i + len(target)] == target:
            return wt[i][1]
    raise ValueError(f"phrase {phrase!r} not found in the narration")
