"""Scene-to-scene transitions with FFmpeg `xfade`: build one filter graph that chains N clips with the transition the director picked for each cut (never the same one twice in a row)."""
from __future__ import annotations

import subprocess
from pathlib import Path

XFADE_OK = {"fade", "fadeblack", "fadewhite", "fadegrays", "dissolve", "wipeleft", "wiperight", "slideup", "slidedown", "slideleft", "slideright", "circleopen", "circleclose", "pixelize", "zoomin",
            "radial", "smoothleft", "smoothright", "distance"}


def graph(durations: list[float], names: list[str], overlap: float = 0.4) -> tuple[str, float]:
    """filter_complex for clips 0..N-1 (each `[i:v]`), returns (graph, total duration). Offsets account for the overlap eaten by every transition."""
    if len(durations) == 1:
        return "[0:v]null[v]", durations[0]
    parts, total = [], durations[0]
    label = "[0:v]"
    for i in range(1, len(durations)):
        name = names[i - 1] if names[i - 1] in XFADE_OK else "fade"
        off = total - overlap
        parts.append(f"{label}[{i}:v]xfade=transition={name}:duration={overlap}:offset={off:.3f}[x{i}]")
        label = f"[x{i}]"
        total = total + durations[i] - overlap
    parts[-1] = parts[-1].rsplit("[x", 1)[0] + "[v]"
    return ";".join(parts), total


def join(clips: list[Path], durations: list[float], names: list[str], out: Path, overlap: float = 0.4, fps: int = 24) -> float:
    g, total = graph(durations, names, overlap)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips:
        cmd += ["-i", str(c)]
    cmd += ["-filter_complex", g, "-map", "[v]", "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return total
