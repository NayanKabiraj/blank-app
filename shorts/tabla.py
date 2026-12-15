"""A synthesized tabla loop for the Rupkothar Shorts background (owner, 15 Dec 2026: "mute the cooking sound and add a tabla background music").

No music file is bought or copied: the strokes are generated here (a tuned right drum "dayan" and a bass left drum "bayan" with a pitch bend), played as the
16-beat teental theka (Dha Dhin Dhin Dha | Dha Dhin Dhin Dha | Dha Tin Tin Ta | Ta Dhin Dhin Dha) at a steady, calm tempo.

    python -m shorts.tabla out.wav [seconds] [bpm]          # the tabla theka loop
    python -m shorts.tabla --bengali out.wav [seconds]      # tanpura drone + bansuri (raga Khamaj) + soft kaharwa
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


def _dayan(kind: str, clean: bool = False) -> np.ndarray:
    """The tuned right drum: Na/Tin (bright rim ring), Tun (the open, longer ring)."""
    f, decay = {"na": (588.0, 0.16), "tin": (441.0, 0.28), "tun": (331.0, 0.55)}[kind]
    n = int(SR * decay * 5)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * _env(n, decay / r) for r, a in ((1.0, 1.0), (2.0, 0.45), (2.76, 0.22), (4.1, 0.1)))
    click = np.random.default_rng(1).standard_normal(n) * _env(n, 0.004) * 0.5
    return s if clean else s + click


def _bayan(long: bool = False, clean: bool = False) -> np.ndarray:
    """The bass left drum: a low tone whose pitch falls as the palm presses (the tabla 'ge' sound)."""
    decay = 0.5 if long else 0.34
    n = int(SR * decay * 4)
    t = np.arange(n) / SR
    f = 82.0 + 58.0 * np.exp(-t / 0.09)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * _env(n, decay) + 0.25 * np.sin(2 * ph) * _env(n, decay / 2)
    thud = np.random.default_rng(2).standard_normal(n) * _env(n, 0.012) * 0.25
    return s if clean else s + thud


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


def _pluck(f: float, dur: float = 3.2) -> np.ndarray:
    """One tanpura / ektara string: a bright, buzzing pluck that rings and fades (the Bengali folk and Rabindrasangeet drone)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = sum(a / (k ** 0.8) * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (dur / (1 + 0.45 * k))) for k, a in zip(range(1, 9), (1.0, 0.9, 0.8, 0.7, 0.55, 0.4, 0.3, 0.2)))
    return s * np.minimum(1.0, t / 0.01)


def _flute(notes: list[tuple[float, float]], beat: float) -> np.ndarray:
    """A bansuri line: (frequency Hz or 0 for a rest, beats). Breathy, with a gentle vibrato, and a short glide between notes."""
    rng = np.random.default_rng(7)
    out, ph, prev = [], 0.0, None
    for f, beats in notes:
        n = int(SR * beat * beats)
        if f <= 0:
            out.append(np.zeros(n))
            prev = None
            continue
        t = np.arange(n) / SR
        glide = np.minimum(1.0, t / 0.07)
        fr = f if prev is None else prev + (f - prev) * glide
        fr = fr * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1.0, t / 0.4))
        ph_arr = ph + 2 * np.pi * np.cumsum(fr) / SR
        ph = float(ph_arr[-1])
        tone = np.sin(ph_arr) + 0.32 * np.sin(2 * ph_arr) + 0.1 * np.sin(3 * ph_arr)
        breath = np.convolve(rng.standard_normal(n), np.ones(24) / 24, mode="same") * 0.35
        env = np.minimum(1.0, t / 0.09) * np.minimum(1.0, (t[-1] - t) / 0.12 + 0.0) ** 0.7
        out.append((tone + breath) * env)
        prev = f
    return np.concatenate(out)


# Raga Khamaj in D (the sweet, light mood of many Bengali songs): D E F# G A B C D
_D, _E, _F, _G, _A, _B, _C, _D2 = 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 523.25, 587.33
PHRASE = [(_A, 1.5), (_B, 0.5), (_A, 1.0), (_G, 1.0), (_F, 1.0), (_E, 1.0), (_D, 2.0), (0, 1.0),
          (_D2, 1.5), (_C, 0.5), (_B, 1.0), (_A, 1.0), (_B, 1.0), (_A, 1.0), (_G, 1.0), (_F, 1.0), (_E, 1.0), (_D, 2.5), (0, 1.5)]


def make_bengali(out: str | Path, seconds: float = 60.0, bpm: float = 76.0) -> Path:
    """A calm Bengali-sounding bed: a tanpura/ektara drone (Pa Sa Sa Sa), a bansuri melody in raga Khamaj and a soft, clean kaharwa tabla (no noise bursts)."""
    n = int(SR * seconds)
    beat = 60 / bpm
    buf = np.zeros(n + 6 * SR)
    # drone: Pa(A2) Sa(D3) Sa(D3) Sa(D2), one pluck every 0.9 beat
    cyc = [110.0, 146.83, 146.83, 73.42]
    i = 0
    while i * beat * 0.9 < seconds:
        at = int(i * beat * 0.9 * SR)
        snd = _pluck(cyc[i % 4])
        buf[at:at + len(snd)] += snd * 0.16
        i += 1
    # melody, repeated with a rest between rounds
    line = _flute(PHRASE, beat)
    pos = int(1.5 * beat * SR)
    while pos < n:
        end = min(len(buf), pos + len(line))
        buf[pos:end] += line[: end - pos] * 0.42
        pos += len(line) + int(2 * beat * SR)
    # soft kaharwa: Dha Ge Na Ti Na Ka Dhi Na, eighth notes, played quietly
    kaharwa = "Dha Ge Na Ti Na Ka Dhi Na".split()
    eighth = int(SR * beat / 2)
    j = 0
    while j * eighth < n:
        name = kaharwa[j % 8]
        t = np.zeros(SR)
        if name in ("Dha", "Ge"):
            b_ = _bayan(clean=True)[:SR]
            t[: len(b_)] = b_ * (0.5 if name == "Dha" else 0.35)
        if name in ("Dha", "Na", "Ti", "Dhi"):
            d_ = _dayan("na" if name != "Dhi" else "tun", clean=True)
            t[: len(d_)] += d_[:SR] * 0.1
        k = j * eighth
        buf[k:k + SR] += t[: len(buf) - k] if k + SR <= len(buf) else t[: len(buf) - k]
        j += 1
    room = buf.copy()
    for d, g in ((0.06, 0.3), (0.13, 0.2), (0.24, 0.12)):
        k = int(SR * d)
        room[k:] += buf[:-k] * g
    buf = room[:n]
    buf /= max(1e-9, np.abs(buf).max())
    fade = int(SR * 1.8)
    buf[:int(SR * 0.6)] *= np.linspace(0, 1, int(SR * 0.6))
    buf[-fade:] *= np.linspace(1, 0, fade)
    pcm = (buf * 0.9 * 32767).astype("<i2")
    out = Path(out)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out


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
    if sys.argv[1] == "--bengali":
        print(make_bengali(sys.argv[2], *(float(x) for x in sys.argv[3:4])))
    else:
        print(make(sys.argv[1], *(float(x) for x in sys.argv[2:4])))
