"""Render one scene spec headlessly and assemble the frames with FFmpeg.

    python -m shorts.cinematic3d.render spec.json --out dir [--preview] [--engine CYCLES]

Uses `bpy` in-process when this Python has it; otherwise runs the render in the interpreter named by CINEMATIC3D_PYTHON (a venv with `pip install bpy`), so the rest of the pipeline can stay in the
repository's normal environment. Frames go to <out>/frames, the clip to <out>/clip.mp4 (H.264, yuv420p)."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import ROOT


def have_bpy() -> bool:
    return importlib.util.find_spec("bpy") is not None


def bpy_python() -> str | None:
    if have_bpy():
        return sys.executable
    for c in (os.environ.get("CINEMATIC3D_PYTHON"), "/tmp/bpyenv/bin/python", str(ROOT / ".venv-bpy" / "bin" / "python")):
        if c and Path(c).exists():
            return c
    return None


def render_frames(spec_path: Path, frames_dir: Path, preview: bool = False, engine: str | None = None) -> dict:
    py = bpy_python()
    if not py:
        raise RuntimeError("Blender (bpy) is not installed: pip install bpy==5.2.5 (Python 3.13) or set CINEMATIC3D_PYTHON, see shorts/cinematic3d/README.md")
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    cmd = [py, "-m", "shorts.cinematic3d.blender.render_scene", str(spec_path), str(frames_dir)] + (["--preview"] if preview else []) + (["--engine", engine] if engine else [])
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(ROOT)})
    if r.returncode != 0:
        raise RuntimeError(f"Blender render failed ({r.returncode}):\n{(r.stdout + r.stderr)[-2500:]}")
    return json.loads((frames_dir / "render_info.json").read_text(encoding="utf-8"))


def frames_to_clip(frames_dir: Path, out: Path, fps: int, out_size: tuple[int, int] | None = None, step: int = 1, glow: float = 0.0, source_fps: int | None = None, interpolate: bool = False) -> Path:
    """PNG frames -> H.264 clip. `step` > 1 (previews) lowers the input rate; `out_size` scales with Lanczos (finals render small and are scaled up, 720x1280 -> 1080x1920); `glow` adds a cheap bloom
    (blurred copy blended with `screen` in RGB: blending in YUV tints the chroma planes) because Blender's compositor is not used."""
    vf = []
    if interpolate and step > 1:
        vf.append(f"framerate=fps={fps}")      # blends neighbouring frames: 12 fps render -> 24 fps
    if glow > 0:
        vf.append(f"format=gbrp,split[a][b];[a]gblur=sigma=10,eq=brightness=0.02[g];[b][g]blend=all_mode=screen:all_opacity={glow}")
    if out_size:
        vf.append(f"scale={out_size[0]}:{out_size[1]}:flags=lanczos")
    vf.append("format=yuv420p")
    # a filter graph with a split needs -filter_complex; join with commas after the first segment
    graph = ",".join(vf)
    inp_fps = (fps / step) if step > 1 else fps
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{inp_fps}", "-pattern_type", "glob", "-i", str(frames_dir / "f_*.png"), "-vf", graph, "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--engine", default=None)
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    info = render_frames(Path(a.spec), out / "frames", a.preview, a.engine)
    fast = bool(spec.get("fast")) and not a.preview
    step = 6 if a.preview else (2 if fast else 1)
    clip = frames_to_clip(out / "frames", out / ("preview.mp4" if a.preview else "clip.mp4"), spec["fps"], tuple(spec.get("out_size") or []) or None, step, spec.get("glow", 0.0), interpolate=fast)
    print(json.dumps({**info, "clip": str(clip)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
