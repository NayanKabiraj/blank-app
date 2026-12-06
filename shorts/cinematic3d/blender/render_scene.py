"""Run inside a Python that has `bpy`: build one scene from a spec and render its frames (PNG) to a directory.

    python -m shorts.cinematic3d.blender.render_scene spec.json OUTDIR [--preview] [--engine CYCLES]

--preview renders 270x480 with few samples and only every 6th frame (a contact sheet in seconds); without it the scene is rendered at spec size and samples."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import bpy

from . import core, scenes


def main(spec_path: str, out_dir: str, preview: bool = False, engine: str | None = None) -> dict:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    scene = core.reset()
    eng = core.choose_engine(engine)
    w, h = spec["size"]
    fps, dur = spec["fps"], spec["duration"]
    frames = int(round(dur * fps)) + 1
    samples = spec.get("samples", 24)
    fast = bool(spec.get("fast")) and not preview
    step = 2 if fast else 1          # fast: render every 2nd frame (12 fps), FFmpeg interpolates back to 24
    if fast:
        samples = min(samples, 8)
    if preview:
        w, h, samples, step = max(2, w // 2) // 2 * 2, max(2, h // 2) // 2 * 2, 8, 6
    t0 = time.time()
    built = scenes.build_scene(spec)
    core.setup_render(scene, w, h, fps, frames, eng, samples, motion_blur=spec.get("motion_blur", True) and not preview, threads=spec.get("threads", 0), fast=fast)
    scene.frame_step = step
    scene.render.filepath = str(out / "f_")
    build_s = time.time() - t0
    t1 = time.time()
    bpy.ops.render.render(animation=True)
    n = len(list(out.glob("f_*.png")))
    info = {"engine": eng, "size": [w, h], "samples": samples, "frames_rendered": n, "frames_total": frames, "build_seconds": round(build_s, 1), "render_seconds": round(time.time() - t1, 1)}
    (out / "render_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


if __name__ == "__main__":
    a = sys.argv[1:]
    eng = a[a.index("--engine") + 1] if "--engine" in a else None
    print(json.dumps(main(a[0], a[1], "--preview" in a, eng)))
