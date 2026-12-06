"""Quality control before a video counts as finished. Pure functions over ffprobe/ffmpeg output and frame arrays, so they are testable without Blender.

Checks: dimensions, duration, black frames, frozen frames, motion smoothness (no jumps between neighbouring frames), narration sync (scene starts vs the narration timeline), repetition against the ledger,
and render errors. `run_checks` returns {"ok": bool, "checks": [{"name", "ok", "detail"}]}; nothing is hidden: a failed check says why."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration", "-show_entries", "format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    st = d["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return {"width": st["width"], "height": st["height"], "fps": num / den, "duration": float(st.get("duration") or d["format"]["duration"]), "frames": int(st.get("nb_frames") or 0)}


def black_and_freeze(path: Path) -> dict:
    """ffmpeg blackdetect + freezedetect: seconds of black and seconds of a frozen picture."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", "blackdetect=d=0.2:pix_th=0.04,freezedetect=n=-60dB:d=1.2", "-an", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr
    black = sum(float(x) for x in re.findall(r"black_duration:([\d.]+)", txt))
    freeze = sum(float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", txt))
    return {"black_seconds": black, "freeze_seconds": freeze}


def frame_diffs(path: Path, size: int = 64) -> list[float]:
    """Mean absolute difference between consecutive frames (grey, tiny): the smoothness signal."""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"scale={size}:{size},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, dtype=np.uint8).reshape(-1, size * size).astype(np.float32)
    return [float(np.mean(np.abs(a[i + 1] - a[i]))) for i in range(len(a) - 1)]


def smoothness(diffs: list[float], cuts: list[int] | None = None, spike: float = 6.0, window: int = 2) -> dict:
    """A jump = a diff far above the median diff that is not at a planned cut (cuts = frame indices). Returns the worst ratio and the frames that jumped."""
    d = np.array(diffs)
    if len(d) < 4:
        return {"worst_ratio": 0.0, "jumps": []}
    med = max(float(np.median(d)), 0.05)
    skip = set()
    for c in cuts or []:
        skip.update(range(max(0, c - window), c + window + 1))
    ratios = [(i, float(v / med)) for i, v in enumerate(d) if i not in skip]
    jumps = [i for i, r in ratios if r > spike]
    return {"worst_ratio": round(max((r for _, r in ratios), default=0.0), 2), "jumps": jumps, "median_diff": round(med, 3)}


def sync_error(scene_starts: list[float], timeline_starts: list[float]) -> float:
    """Largest gap (seconds) between where a scene starts and where its narration starts."""
    return max((abs(a - b) for a, b in zip(scene_starts, timeline_starts)), default=0.0)


def repetition(signature: str, history: list[dict]) -> str | None:
    for h in history:
        if h.get("signature") == signature:
            return h.get("topic", "?")
    return None


def audio_leak(path: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(r.stdout.strip())


def run_checks(video: Path, expect: dict, signature: str | None = None, history: list[dict] | None = None, scene_starts: list[float] | None = None, timeline_starts: list[float] | None = None,
               cuts_frames: list[int] | None = None, render_errors: list[str] | None = None, cut_window: int = 2) -> dict:
    """expect: {"width","height","duration","tolerance"(s), "fps"}. All thresholds are stated in the detail text."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    p = probe(video)
    add("dimensions", (p["width"], p["height"]) == (expect["width"], expect["height"]), f"{p['width']}x{p['height']} (expected {expect['width']}x{expect['height']})")
    tol = expect.get("tolerance", 0.15)
    add("duration", abs(p["duration"] - expect["duration"]) <= tol, f"{p['duration']:.2f}s (expected {expect['duration']}s +/- {tol})")
    if expect.get("fps"):
        add("frame rate", abs(p["fps"] - expect["fps"]) < 0.01, f"{p['fps']:.2f} fps (expected {expect['fps']})")
    bf = black_and_freeze(video)
    add("black frames", bf["black_seconds"] < 0.3, f"{bf['black_seconds']:.2f}s of black (limit 0.3s)")
    add("frozen picture", bf["freeze_seconds"] < 1.0, f"{bf['freeze_seconds']:.2f}s frozen (limit 1.0s)")
    sm = smoothness(frame_diffs(video), cuts_frames, window=cut_window)
    add("animation smoothness", not sm["jumps"], f"worst frame-to-frame jump x{sm['worst_ratio']} the median (limit x6); jumps at frames {sm['jumps'][:6]}")
    if scene_starts is not None and timeline_starts is not None:
        e = sync_error(scene_starts, timeline_starts)
        add("narration sync", e <= 0.12, f"largest scene-start offset {e * 1000:.0f} ms (limit 120 ms)")
    if signature is not None:
        dup = repetition(signature, history or [])
        add("visual repetition", dup is None, "unique look signature" if dup is None else f"same look as {dup!r}")
    add("render errors", not render_errors, "none" if not render_errors else "; ".join(render_errors[:3]))
    return {"ok": all(c["ok"] for c in checks), "checks": checks, "probe": p}
