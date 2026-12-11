"""A natural-sounding rain bed made in code (numpy only): a soft broadband hiss, three layers of random drop patter (leaves, tarp, puddles) and a low body of distant rain,
each channel generated separately so the rain is wide and never loops audibly. Used by the ambient Shorts (`"ambient": true` jobs) under the clips' own sounds."""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100


def _band(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Band-pass by FFT with soft edges."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = np.clip((f - lo) / (lo * 0.5 + 1), 0, 1) * np.clip((hi - f) / (hi * 0.3 + 1), 0, 1)
    return np.fft.irfft(spec * gain, len(x))


def _lowpass(x: np.ndarray, hz: float) -> np.ndarray:
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(spec * np.clip((hz * 1.4 - f) / (hz * 0.8), 0, 1), len(x))


def _drops(rng: np.random.Generator, n: int, rate: float, fc: float, tau: float, level: float) -> np.ndarray:
    """Poisson raindrop clicks: random times, log-normal loudness, each a short ringing burst around `fc` Hz."""
    count = int(rate * n / SR)
    pos = rng.integers(0, n, count)
    amp = rng.lognormal(0.0, 0.6, count) * (rng.random(count) < 0.85)
    train = np.zeros(n)
    np.add.at(train, pos, amp)
    k = int(tau * 8 * SR)
    t = np.arange(k) / SR
    kern = np.exp(-t / tau) * np.sin(2 * np.pi * fc * t + rng.random() * 6.28) * (1 + 0.3 * rng.standard_normal(k))
    size = 1 << int(np.ceil(np.log2(n + k)))
    out = np.fft.irfft(np.fft.rfft(train, size) * np.fft.rfft(kern, size), size)[:n]
    return out * level / (np.std(out) + 1e-9)


def _channel(rng: np.random.Generator, n: int) -> np.ndarray:
    hiss = _band(rng.standard_normal(n), 1500, 9500)
    slow = 1 + 0.18 * _lowpass(rng.standard_normal(n), 0.4)
    hiss = hiss / (np.std(hiss) + 1e-9) * slow * 0.32
    body = _lowpass(np.cumsum(rng.standard_normal(n)) * 0.0, 400) if False else _band(rng.standard_normal(n), 120, 700)
    body = body / (np.std(body) + 1e-9) * 0.14
    leaves = _drops(rng, n, 90, 4200, 0.0035, 0.20)
    tarp = _drops(rng, n, 45, 2300, 0.006, 0.16)
    puddle = _drops(rng, n, 14, 1500, 0.012, 0.10)
    return hiss + body + leaves + tarp + puddle


def synthesize_rain(duration: float, out_wav: Path, seed: int = 7, thunder: bool = False) -> Path:
    """Stereo 16-bit rain bed of `duration` seconds at roughly -24 dBFS RMS (mix it under the other sounds)."""
    n = int(duration * SR)
    rng = np.random.default_rng(seed)
    left, right = _channel(rng, n), _channel(rng, n)
    if thunder:                                              # a few far-away low rumbles
        for k in range(max(1, int(duration // 28))):
            start = int((6 + 28 * k + rng.random() * 10) * SR)
            m = int(3.5 * SR)
            if start + m >= n:
                break
            env = (1 - np.exp(-np.arange(m) / (0.4 * SR))) * np.exp(-np.arange(m) / (1.1 * SR))
            roll = _lowpass(rng.standard_normal(m), 90) * env
            roll = roll / (np.std(roll) + 1e-9) * 0.35
            left[start:start + m] += roll
            right[start:start + m] += roll * 0.9
    stereo = np.stack([left, right], 1)
    stereo *= 0.063 / (np.sqrt(np.mean(stereo ** 2)) + 1e-9)          # about -24 dBFS RMS
    fade = int(1.5 * SR)
    if n > 2 * fade:
        ramp = np.linspace(0, 1, fade)
        stereo[:fade] *= ramp[:, None]
        stereo[-fade:] *= ramp[::-1, None]
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_wav
