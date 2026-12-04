"""Background music.

Default: an original track synthesized with numpy ("classic" style, mood "inspiring") - no downloaded audio, so it cannot be a copyrighted
recording. (Old text, only used with MUSIC_LIBRARY=on:) If you drop royalty-free tracks into assets/music/ (optionally in a sub-folder named after
the mood, e.g. assets/music/calm/), one is picked at random. Otherwise an original
copyright-free track is synthesized on the fly with numpy, so Content ID never flags it.
"""
from __future__ import annotations

import math
import os
import random
import wave
from pathlib import Path

import numpy as np

from . import config

SR = 44100
AUDIO_EXT = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}

# mood -> (bpm, root midi note, chord progression as scale degrees, minor?, drums?)
MOODS = {
    "calm":       (72,  57, [0, 5, 3, 4], False, False),
    "upbeat":     (112, 60, [0, 4, 5, 3], False, True),
    "dramatic":   (90,  50, [0, 5, 2, 6], True,  True),
    "inspiring":  (96,  55, [0, 4, 5, 3], False, True),
    "mysterious": (80,  52, [0, 1, 5, 4], True,  False),
}
MAJOR, MINOR = [0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10]


def pick_track(mood: str) -> Path | None:
    """Third-party tracks from assets/music/ are IGNORED unless MUSIC_LIBRARY=on, so by default every video's music is the
    original code-generated track below (no samples, no recordings, no downloaded audio: nothing for Content ID to match)."""
    if os.getenv("MUSIC_LIBRARY", "off").strip().lower() != "on":
        return None
    for folder in (config.MUSIC_DIR / mood, config.MUSIC_DIR):
        if folder.is_dir():
            tracks = [p for p in folder.iterdir() if p.suffix.lower() in AUDIO_EXT]
            if tracks:
                return random.choice(tracks)
    return None


def _hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def _tone(freq, n, harmonics=(1.0, 0.5, 0.25), detune=0.003):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, amp in enumerate(harmonics, start=1):
        for d in (-detune, detune):
            out += amp * np.sin(2 * np.pi * freq * k * (1 + d) * t + random.random() * 6.28)
    return out


def _reverb(sig: np.ndarray, seconds: float = 2.4, wet: float = 0.38, seed: int = 21) -> np.ndarray:
    """Stereo reverb by FFT convolution with a decaying-noise impulse response (no extra dependencies)."""
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    t = np.arange(n) / SR
    out = np.zeros_like(sig)
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / (seconds / 4.5))
        ir = np.convolve(ir, np.ones(6) / 6, mode="same")           # soften the highs
        ir[: int(SR * 0.012)] *= np.linspace(0, 1, int(SR * 0.012))  # tiny pre-delay ramp
        size = len(sig) + n
        spec = np.fft.rfft(sig[:, ch], size) * np.fft.rfft(ir, size)
        out[:, ch] = np.fft.irfft(spec, size)[: len(sig)]
    out /= max(1e-9, np.abs(out).max()) / max(1e-9, np.abs(sig).max())
    return sig * (1 - wet) + out * wet


def _lowpass(x: np.ndarray, k: int) -> np.ndarray:
    return np.convolve(x, np.ones(k) / k, mode="same")


def _pad_voice(freq: float, n: int, detune=(0.996, 1.0, 1.004)) -> np.ndarray:
    """A warm, slightly detuned pad voice: a few harmonics, low-passed so nothing sparkles or rings."""
    t = np.arange(n) / SR
    v = np.zeros(n)
    for d in detune:
        for h, a in ((1, 1.0), (2, 0.35), (3, 0.16), (4, 0.07)):
            v += a * np.sin(2 * np.pi * freq * d * h * t + h)
    return _lowpass(v, 3) / len(detune)


def synthesize_ambient(mood: str, duration: float, out_wav: Path) -> Path:
    """Warm evolving pads, a deep sub, slow shimmer and a soft room reverb: no plucks, no drums, nothing that pings."""
    bpm, root, prog, minor, _drums = MOODS.get(mood, MOODS["calm"])
    root += random.choice([-2, 0, 2, 3]) - 12
    scale = MINOR if minor else MAJOR
    hold = 4 * 60.0 / bpm * 2                     # each chord lasts two bars
    n_chord = int(SR * hold)
    fade = int(SR * min(2.5, hold * 0.45))
    total = int(SR * duration)
    left, right = np.zeros(total + n_chord + fade), np.zeros(total + n_chord + fade)

    def deg(d, octave=0):
        return root + scale[d % 7] + 12 * (d // 7 + octave)

    k = 0
    while k * n_chord < total:
        s = k * n_chord
        d = prog[(k + k // 8) % len(prog)]
        notes = [deg(d, 1), deg(d + 2, 1), deg(d + 4, 1), deg(d + 7, 1)]
        n = n_chord + fade                          # overlap with the next chord for a seamless blend
        env = np.minimum(1, np.linspace(0, 1, n) * (n / fade)) * np.minimum(1, np.linspace(1, 0, n) * (n / fade))
        for j, nt in enumerate(notes):
            v = _pad_voice(_hz(nt), n) * env * 0.05
            pan = 0.5 + 0.3 * math.sin(j * 1.7 + k)
            left[s:s + n] += v * (1 - pan) * 1.6
            right[s:s + n] += v * pan * 1.6
        sub = np.sin(2 * np.pi * _hz(deg(d, -1)) * np.arange(n) / SR) * env * 0.16      # deep sub
        left[s:s + n] += sub
        right[s:s + n] += sub
        # a high, very quiet shimmer an octave above the pad: it breathes, it never pings
        sh = _pad_voice(_hz(deg(d + 4, 3)), n, (0.998, 1.002)) * env * 0.012 * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 0.7))
        left[s:s + n] += sh
        right[s:s + n] += sh[::-1] * 0.8
        k += 1
    stereo = np.stack([left[:total], right[:total]], axis=1)
    # slow breathing of the whole bed
    swell = 0.9 + 0.1 * np.sin(2 * np.pi * np.arange(total) / SR / 11.0)
    stereo *= swell[:, None]
    stereo = _reverb(stereo)
    f = int(SR * 2.0)
    stereo[:f] *= np.linspace(0, 1, f)[:, None]
    stereo[-f:] *= np.linspace(1, 0, f)[:, None]
    stereo /= max(1e-9, np.abs(stereo).max()) / 0.8
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2), wf.setsampwidth(2), wf.setframerate(SR)
        wf.writeframes((stereo * 32767).astype("<i2").tobytes())
    return out_wav


def synthesize(mood: str, duration: float, out_wav: Path) -> Path:
    """The background track, always generated in code. MUSIC_MOOD (default "inspiring") is used for every video; set MUSIC_MOOD=plan to
    follow each plan's own mood. MUSIC_STYLE=ambient (DEFAULT since 4 Dec 2026, owner choice: warm pads only), classic (the pad + plucked-arpeggio + light drums track), lofi (electric piano + dusty drums, 74-86 BPM) or curious (marimba + pizzicato, 92-108 BPM)."""
    chosen = os.getenv("MUSIC_MOOD", "inspiring").strip().lower()
    if chosen != "plan":
        mood = chosen if chosen in MOODS else "inspiring"
    style = os.getenv("MUSIC_STYLE", "ambient").strip().lower()
    if style == "ambient":
        return synthesize_ambient(mood, duration, out_wav)
    if style == "lofi":
        return synthesize_lofi(mood, duration, out_wav)
    if style == "curious":
        return synthesize_curious(mood, duration, out_wav)
    return synthesize_classic(mood, duration, out_wav)


def synthesize_classic(mood: str, duration: float, out_wav: Path) -> Path:
    bpm, root, prog, minor, drums = MOODS.get(mood, MOODS["calm"])
    root += random.choice([-2, 0, 2, 3])
    scale = MINOR if minor else MAJOR
    beat = 60.0 / bpm
    bar_n = int(SR * beat * 4)
    total = int(SR * duration)
    left, right = np.zeros(total + bar_n), np.zeros(total + bar_n)
    rng = np.random.default_rng()

    def deg(d, octave=0):
        return root + scale[d % 7] + 12 * (d // 7 + octave)

    bar = 0
    while bar * bar_n < total:
        s = bar * bar_n
        d = prog[(bar + bar // 16) % len(prog)]   # the progression shifts every 16 bars, so long tracks keep moving
        chord = [deg(d), deg(d + 2), deg(d + 4)]
        # Soft pad with slow attack/release
        env = np.minimum(1, np.linspace(0, 4, bar_n)) * np.minimum(1, np.linspace(4, 0, bar_n) + 0.3)
        pad = sum(_tone(_hz(n), bar_n) for n in chord) * env * 0.05
        left[s:s + bar_n] += pad
        right[s:s + bar_n] += pad
        # Bass note on each half bar
        half = bar_n // 2
        for h in range(2):
            b = _tone(_hz(chord[0] - 12), half, (1.0, 0.3)) * np.exp(-np.linspace(0, 3, half)) * 0.12
            left[s + h * half:s + (h + 1) * half] += b
            right[s + h * half:s + (h + 1) * half] += b
        # Plucked arpeggio (8th notes), panned
        step = bar_n // 8
        for i in range(8):
            note = chord[[0, 1, 2, 1, 0, 2, 1, 2][i]] + 12 * (1 + (i % 4 == 3))
            p = _tone(_hz(note), step, (1.0, 0.2)) * np.exp(-np.linspace(0, 6, step)) * 0.06
            pan = 0.5 + 0.35 * np.sin(i)
            left[s + i * step:s + (i + 1) * step] += p * (1 - pan)
            right[s + i * step:s + (i + 1) * step] += p * pan
        # Light drums
        if drums and bar > 0:
            q = bar_n // 4
            kick_t = np.arange(int(SR * 0.25)) / SR
            kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-kick_t * 30)) * kick_t) * np.exp(-kick_t * 12) * 0.25
            hat = rng.standard_normal(int(SR * 0.04)) * np.exp(-np.linspace(0, 8, int(SR * 0.04))) * 0.03
            for i in range(4):
                o = s + i * q
                if i in (0, 2):
                    left[o:o + len(kick)] += kick
                    right[o:o + len(kick)] += kick
                for off in (0, q // 2):
                    left[o + off:o + off + len(hat)] += hat
                    right[o + off:o + off + len(hat)] += hat
        bar += 1

    stereo = np.stack([left[:total], right[:total]], axis=1)
    fade = int(SR * 1.5)
    stereo[:fade] *= np.linspace(0, 1, fade)[:, None]
    stereo[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stereo /= max(1e-9, np.abs(stereo).max()) / 0.8
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2), wf.setsampwidth(2), wf.setframerate(SR)
        wf.writeframes((stereo * 32767).astype("<i2").tobytes())
    return out_wav

# ---------------------------------------------------------------------------------------------------------------------------------------------
# 4 Dec 2026: two warmer, more "produced" original styles (still 100 % code-generated: no samples, no recordings, nothing for Content ID to match).
#   lofi    - a soft lo-fi bed: Rhodes-like electric piano on 9th chords, round bass, dusty kick / snare / swung hats, a sparse echoing melody, a little vinyl dust (75-86 BPM)
#   curious - brighter and lighter for science/curiosity videos: marimba-like arpeggio and melody, pizzicato bass, soft shaker (96-108 BPM)
# Explainer guides put such beds at about 75-115 BPM, instrumental and steady, mixed well under the voice (the mixer ducks it further).
# ---------------------------------------------------------------------------------------------------------------------------------------------
LOFI_PROG = [(2, [0, 3, 7, 10, 14]), (7, [0, 4, 7, 10, 14]), (0, [0, 4, 7, 11, 14]), (9, [0, 3, 7, 10, 14])]       # Dm9 G9 Cmaj9 Am9 (semitones above each chord root)
PENTA = [0, 2, 4, 7, 9]


def _env_decay(n: int, tau: float, attack: float = 0.006) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1.0, t / attack) * np.exp(-t / tau)


def _epiano(freq: float, n: int, tau: float = 1.1) -> np.ndarray:
    """A Rhodes-ish electric piano note: warm partials, a short bright 'tine' on the attack, slow decay."""
    t = np.arange(n) / SR
    v = np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.7) + 0.18 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t / 0.35)
    v += 0.22 * np.sin(2 * np.pi * freq * 7.02 * t) * np.exp(-t / 0.08)          # the tine
    return v * _env_decay(n, tau)


def _marimba(freq: float, n: int, tau: float = 0.35) -> np.ndarray:
    t = np.arange(n) / SR
    v = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.08) + 0.12 * np.sin(2 * np.pi * freq * 9.2 * t) * np.exp(-t / 0.04)
    return v * _env_decay(n, tau, 0.003)


def _add(buf_l: np.ndarray, buf_r: np.ndarray, start: int, sig: np.ndarray, pan: float = 0.5, gain: float = 1.0) -> None:
    if start < 0 or start >= len(buf_l):
        return
    sig = sig[: len(buf_l) - start] * gain
    buf_l[start:start + len(sig)] += sig * (1 - pan) * 1.4
    buf_r[start:start + len(sig)] += sig * pan * 1.4


def _echo(stereo: np.ndarray, delay: float, fb: float, wet: float) -> np.ndarray:
    d = int(SR * delay)
    out = stereo.copy()
    for k in range(1, 4):
        sh = d * k
        if sh >= len(stereo):
            break
        out[sh:, 0] += wet * fb ** (k - 1) * stereo[:-sh, 1]          # ping-pong
        out[sh:, 1] += wet * fb ** (k - 1) * stereo[:-sh, 0]
    return out


def _drum_kick(n=0.3):
    t = np.arange(int(SR * n)) / SR
    return np.sin(2 * np.pi * (46 + 70 * np.exp(-t * 28)) * t) * np.exp(-t * 11)


def _drum_snare(rng, n=0.22):
    t = np.arange(int(SR * n)) / SR
    noise = rng.standard_normal(len(t))
    noise = noise - _lowpass(noise, 6)                                  # take the lows out: a papery snap
    return (noise * 0.6 + np.sin(2 * np.pi * 185 * t) * 0.5) * np.exp(-t * 22)


def _drum_hat(rng, n=0.05):
    t = np.arange(int(SR * n)) / SR
    noise = rng.standard_normal(len(t))
    return (noise - _lowpass(noise, 4)) * np.exp(-t * 70)


def _finish(left: np.ndarray, right: np.ndarray, total: int, wet: float, out_wav: Path, echo: tuple[float, float, float] | None = None) -> Path:
    stereo = np.stack([left[:total], right[:total]], axis=1)
    if echo:
        stereo = _echo(stereo, *echo)
    stereo = _reverb(stereo, seconds=1.8, wet=wet)
    stereo[:, 0] = _lowpass(stereo[:, 0], 3)                              # warm: shave the harshest top
    stereo[:, 1] = _lowpass(stereo[:, 1], 3)
    fade = int(SR * 1.5)
    stereo[:fade] *= np.linspace(0, 1, fade)[:, None]
    stereo[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stereo /= max(1e-9, np.abs(stereo).max()) / 0.8
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2), wf.setsampwidth(2), wf.setframerate(SR)
        wf.writeframes((stereo * 32767).astype("<i2").tobytes())
    return out_wav


def synthesize_lofi(mood: str, duration: float, out_wav: Path) -> Path:
    rng = np.random.default_rng()
    bpm = {"calm": 74, "mysterious": 76, "dramatic": 80, "inspiring": 82, "upbeat": 86}.get(mood, 80)
    key = random.choice([-3, -1, 0, 2, 3])                               # transpose the whole progression
    beat = 60.0 / bpm
    bar_n = int(SR * beat * 4)
    total = int(SR * duration)
    left, right = np.zeros(total + 3 * bar_n), np.zeros(total + 3 * bar_n)
    swing = int(SR * beat * 0.11)
    bar = 0
    while bar * bar_n < total:
        s = bar * bar_n
        root_pc, chord = LOFI_PROG[bar % 4]
        base = 48 + root_pc + key                                          # chord root around C3
        notes = [base + 12 + iv for iv in chord]                           # voicing around middle C
        # electric piano: the chord on beat 1 and a softer, syncopated re-hit on the "and" of 2
        for hit, off, g in ((0, 0.0, 1.0), (1, 1.5, 0.7)):
            t0 = s + int(SR * beat * off) + (swing if hit else 0)
            for j, nt in enumerate(notes):
                _add(left, right, t0 + j * int(SR * 0.012), _epiano(_hz(nt), int(SR * beat * 3.2)), pan=0.35 + 0.3 * (j / 4), gain=0.05 * g)
        # round bass: root on 1, a fifth pickup on the last 8th, root again on 3
        for off, nt, ln, g in ((0.0, base - 12, 1.8, 1.0), (2.0, base - 12, 1.2, 0.8), (3.5, base - 12 + 7, 0.5, 0.6)):
            n = int(SR * beat * ln)
            t = np.arange(n) / SR
            b = (np.sin(2 * np.pi * _hz(nt) * t) + 0.25 * np.sin(2 * np.pi * _hz(nt) * 2 * t)) * _env_decay(n, 0.9 * ln, 0.01)
            _add(left, right, s + int(SR * beat * off), b, pan=0.5, gain=0.16 * g)
        # drums: kick 1 and 3 (with a ghost kick), snare 2 and 4 (soft), swung closed hats
        for off, g in ((0.0, 1.0), (2.0, 0.9), (2.75, 0.5)):
            _add(left, right, s + int(SR * beat * off), _drum_kick(), 0.5, 0.2 * g)
        for off in (1.0, 3.0):
            _add(left, right, s + int(SR * beat * off), _drum_snare(rng), 0.55, 0.07)
        for i in range(8):
            t0 = s + int(SR * beat * i * 0.5) + (swing if i % 2 else 0)
            _add(left, right, t0, _drum_hat(rng), 0.62 if i % 2 else 0.4, 0.024 * (1.0 if i % 2 == 0 else 0.6) * (0.8 + 0.4 * rng.random()))
        # a sparse melody: two or three notes from a pentatonic scale, every other bar, with an echo added at the end
        if bar % 2 == 1 and bar > 1:
            pos = sorted(rng.choice([0.5, 1.0, 1.5, 2.5, 3.0], size=int(rng.integers(2, 4)), replace=False))
            for off in pos:
                nt = 72 + key + int(rng.choice(PENTA)) + 12 * int(rng.integers(0, 2)) - 12 * int(rng.integers(0, 2))
                _add(left, right, s + int(SR * beat * off), _marimba(_hz(nt), int(SR * 0.9), 0.5), 0.5 + 0.2 * rng.standard_normal() * 0.3, 0.06)
        bar += 1
    # vinyl dust and tape hiss under everything
    n_all = total + 3 * bar_n
    dust = (rng.random(n_all) < 0.0007) * rng.standard_normal(n_all) * 0.025
    hiss = _lowpass(rng.standard_normal(n_all), 40) * 0.006
    left += dust + hiss
    right += np.roll(dust, 977) + np.roll(hiss, 313)
    return _finish(left, right, total, 0.22, out_wav, echo=(beat * 0.75, 0.45, 0.22))


def synthesize_curious(mood: str, duration: float, out_wav: Path) -> Path:
    rng = np.random.default_rng()
    bpm = {"calm": 96, "mysterious": 92, "dramatic": 100, "inspiring": 104, "upbeat": 108}.get(mood, 102)
    key = random.choice([-2, 0, 2, 3, 5])
    beat = 60.0 / bpm
    bar_n = int(SR * beat * 4)
    total = int(SR * duration)
    left, right = np.zeros(total + 3 * bar_n), np.zeros(total + 3 * bar_n)
    prog = [(0, [0, 4, 7, 11]), (9, [0, 3, 7, 10]), (5, [0, 4, 7, 11]), (7, [0, 4, 7, 10])]          # C Am F G (maj7 / m7 / maj7 / 7)
    bar = 0
    while bar * bar_n < total:
        s = bar * bar_n
        root_pc, chord = prog[(bar + bar // 16) % 4]
        base = 48 + root_pc + key
        tones = [base + 12 + iv for iv in chord]
        # warm pad underneath, slow swell
        n = bar_n
        env = np.minimum(1, np.linspace(0, 4, n)) * np.minimum(1, np.linspace(4, 0, n) + 0.35)
        pad = sum(np.sin(2 * np.pi * _hz(tt) * np.arange(n) / SR) + 0.25 * np.sin(2 * np.pi * _hz(tt) * 2 * np.arange(n) / SR) for tt in tones[:3]) * env
        _add(left, right, s, pad, 0.5, 0.018)
        # marimba arpeggio in eighths, rising then falling, with accents
        order = [0, 1, 2, 3, 2, 1, 2, 1]
        for i, o in enumerate(order):
            nt = tones[o] + (12 if i in (3, 6) else 0)
            _add(left, right, s + int(SR * beat * i * 0.5), _marimba(_hz(nt + 12), int(SR * 0.6), 0.3), 0.3 + 0.4 * (i / 7), 0.07 * (1.15 if i % 4 == 0 else 0.8))
        # a little melody phrase every second bar
        if bar % 2 == 1:
            for off, deg in ((0.0, 4), (1.0, 2), (1.5, 3), (3.0, 1)):
                nt = base + 24 + [0, 2, 4, 7, 9][deg % 5]
                _add(left, right, s + int(SR * beat * off), _marimba(_hz(nt), int(SR * 0.8), 0.45), 0.6, 0.08)
        # pizzicato bass on 1 and 3 (and an offbeat pickup), soft shaker on offbeats
        for off, nt, g in ((0.0, base - 12, 1.0), (2.0, base - 12 + 7, 0.8), (3.5, base - 12, 0.5)):
            nn = int(SR * 0.4)
            t = np.arange(nn) / SR
            _add(left, right, s + int(SR * beat * off), (np.sin(2 * np.pi * _hz(nt) * t) + 0.3 * np.sin(2 * np.pi * _hz(nt) * 2 * t)) * _env_decay(nn, 0.16, 0.004), 0.5, 0.2 * g)
        for i in range(8):
            _add(left, right, s + int(SR * beat * i * 0.5), _drum_hat(rng, 0.04), 0.5 + 0.3 * (i % 2), 0.03 * (1.0 if i % 2 else 0.5))
        if bar > 0 and bar % 4 != 3:
            _add(left, right, s, _drum_kick(0.22), 0.5, 0.12)
            _add(left, right, s + int(SR * beat * 2), _drum_kick(0.22), 0.5, 0.1)
        bar += 1
    return _finish(left, right, total, 0.2, out_wav, echo=(beat * 0.75, 0.35, 0.12))

