"""A synthesized tabla loop for the Rupkothar Shorts background (owner, 15 Dec 2026: "mute the cooking sound and add a tabla background music").

No music file is bought or copied: the strokes are generated here (a tuned right drum "dayan" and a bass left drum "bayan" with a pitch bend), played as the
16-beat teental theka (Dha Dhin Dhin Dha | Dha Dhin Dhin Dha | Dha Tin Tin Ta | Ta Dhin Dhin Dha) at a steady, calm tempo.

    python -m shorts.tabla out.wav [seconds] [bpm]
"""
from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
THEKA = "Dha Dhin Dhin Dha Dha Dhin Dhin Dha Dha Tin Tin Ta Ta Dhin Dhin Dha".split()


def _env(n: int, decay: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.exp(-t / decay)


def _dayan(kind: str) -> np.ndarray:
    """The tuned right drum: Na/Tin (bright rim ring), Tun (the open, longer ring)."""
    f, decay = {"na": (588.0, 0.16), "tin": (441.0, 0.28), "tun": (331.0, 0.55)}[kind]
    n = int(SR * decay * 5)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * _env(n, decay / r) for r, a in ((1.0, 1.0), (2.0, 0.45), (2.76, 0.22), (4.1, 0.1)))
    click = np.random.default_rng(1).standard_normal(n) * _env(n, 0.004) * 0.5
    return s + click


def _bayan(long: bool = False) -> np.ndarray:
    """The bass left drum: a low tone whose pitch falls as the palm presses (the tabla 'ge' sound)."""
    decay = 0.5 if long else 0.34
    n = int(SR * decay * 4)
    t = np.arange(n) / SR
    f = 82.0 + 58.0 * np.exp(-t / 0.09)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * _env(n, decay) + 0.25 * np.sin(2 * ph) * _env(n, decay / 2)
    thud = np.random.default_rng(2).standard_normal(n) * _env(n, 0.012) * 0.25
    return s + thud


def _put(buf: np.ndarray, at: int, snd: np.ndarray, gain: float) -> None:
    end = min(len(buf), at + len(snd))
    buf[at:end] += snd[: end - at] * gain


def stroke(buf: np.ndarray, at: int, name: str, accent: float = 1.0) -> None:
    if name == "Dha":
        _put(buf, at, _dayan("na"), 0.5 * accent)
        _put(buf, at, _bayan(), 0.9 * accent)
    elif name == "Dhin":
        _put(buf, at, _dayan("tun"), 0.45 * accent)
        _put(buf, at, _bayan(True), 0.8 * accent)
    elif name == "Tin":
        _put(buf, at, _dayan("tin"), 0.5 * accent)
    elif name == "Ta":
        _put(buf, at, _dayan("na"), 0.45 * accent)


def make(out: str | Path, seconds: float = 60.0, bpm: float = 104.0) -> Path:
    beat = int(SR * 60 / bpm)
    n = int(SR * seconds)
    buf = np.zeros(n + SR, dtype=np.float64)
    i = 0
    while i * beat < n:
        name = THEKA[i % 16]
        stroke(buf, i * beat, name, 1.15 if i % 16 == 0 else 1.0)       # the first beat (sam) is a little stronger
        i += 1
    # a short room: three soft echoes
    room = buf.copy()
    for d, g in ((0.045, 0.28), (0.093, 0.18), (0.17, 0.1)):
        k = int(SR * d)
        room[k:] += buf[:-k] * g
    buf = room[:n]
    buf /= max(1e-9, np.abs(buf).max())
    fade = int(SR * 1.5)
    buf[:int(SR * 0.4)] *= np.linspace(0, 1, int(SR * 0.4))
    buf[-fade:] *= np.linspace(1, 0, fade)
    pcm = (buf * 0.9 * 32767).astype("<i2")
    out = Path(out)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    print(make(sys.argv[1], *(float(x) for x in sys.argv[2:4])))
