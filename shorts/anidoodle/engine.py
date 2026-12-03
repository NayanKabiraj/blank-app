"""The anidoodle engine: a pinned checkout of alexgreensh/anidoodle (Apache-2.0) plus our chalk library and the day's film staged into it, rendered with its own
Playwright/Chromium pipeline (`tools/render.mjs`, `tools/still.mjs`). Nothing here talks to the network except the one-time clone and `npm install`."""
from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import ROOT, film_dir

log = logging.getLogger(__name__)
CHECKOUT = Path(os.environ.get("ANIDOODLE_ENGINE_DIR", ROOT / ".anidoodle-engine"))
PIN = (ROOT / "anidoodle" / "ENGINE_PIN").read_text(encoding="utf-8").strip()
FPS = 30


def engine_dir() -> Path:
    return CHECKOUT / "skills" / "anidoodle" / "engine"


def ensure_engine() -> Path:
    """Clone the pinned commit once and `npm install` its dependencies (esbuild, playwright-core, three)."""
    e = engine_dir()
    if not (CHECKOUT / ".git").exists():
        CHECKOUT.parent.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"}
        subprocess.run(["git", "init", "-q", str(CHECKOUT)], check=True)
        subprocess.run(["git", "-C", str(CHECKOUT), "remote", "add", "origin", "https://github.com/alexgreensh/anidoodle"], check=True)
        subprocess.run(["git", "-C", str(CHECKOUT), "fetch", "-q", "--depth", "1", "origin", PIN], check=True, env=env)
        subprocess.run(["git", "-C", str(CHECKOUT), "checkout", "-q", "FETCH_HEAD"], check=True, env=env)
    if not (e / "node_modules").exists():
        subprocess.run(["npm", "install", "--omit=optional", "--no-audit", "--no-fund"], cwd=e, check=True)
    return e


def _safe(film_id: str) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9_]{2,40}", film_id):
        raise ValueError(f"film id {film_id!r}: lowercase letters, digits and underscores only")
    return film_id


def stage(film_id: str, timing: dict) -> Path:
    """Copy our chalk library and the film into the engine, write the film's timing.json (from the real narration) and its host page."""
    film_id = _safe(film_id)
    e = ensure_engine()
    lib = e / "src" / "canvas-core" / "chalklib"
    lib.mkdir(parents=True, exist_ok=True)
    for lib_file in sorted((ROOT / "anidoodle" / "chalklib").glob("*.ts")):   # chalk.ts + every look library (stick, pixel, paint, ...)
        shutil.copy2(lib_file, lib / lib_file.name)
    src = (film_dir(film_id) / "film.ts").read_text(encoding="utf-8")
    # the engine loads a film as `export { <name> as film } from "./src/canvas-core/<name>"`: stage the module under that name
    src = src.replace('"./timing.json"', f'"./{film_id}.timing.json"').replace('"../../chalklib/', '"./chalklib/')
    src, n = re.subn(r"export const film\b", f"export const {film_id}", src)
    if n != 1:
        raise ValueError(f"film {film_id!r}: it must contain exactly one `export const film = chalkFilm(...)`")
    cc = e / "src" / "canvas-core"
    (cc / f"{film_id}.ts").write_text(src, encoding="utf-8")
    (cc / f"{film_id}.timing.json").write_text(json.dumps(timing, ensure_ascii=False), encoding="utf-8")
    (e / "src" / "hosts" / f"page-{film_id}.ts").write_text(f'import {{ {film_id} }} from "../canvas-core/{film_id}";\nimport {{ mountFilm }} from "./page";\nmountFilm({film_id});\n', encoding="utf-8")
    return e


def render(film_id: str, out: Path) -> Path:
    """The whole film as a silent H.264 MP4 (1080x1920, 30 fps)."""
    e = engine_dir()
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["node", "tools/render.mjs", _safe(film_id), "--out", str(out)], cwd=e, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(f"anidoodle render failed ({r.returncode}):\n{(r.stdout + r.stderr)[-1800:]}")
    return out


def still(film_id: str, frame: int, out: Path) -> Path:
    e = engine_dir()
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["node", "tools/still.mjs", _safe(film_id), "--frame", str(frame), "--out", str(out)], cwd=e, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(f"anidoodle still failed ({r.returncode}):\n{(r.stdout + r.stderr)[-1800:]}")
    return out


def make_timing(timeline: list[tuple[float, float, str]], total: float, lang: str) -> dict:
    """timing.json for the film: one entry per narration scene (the last one is the closing-line outro)."""
    return {"fps": FPS, "total": round(total, 3), "lang": lang,
            "scenes": [{"start": round(s, 3), "end": round(e, 3), "text": t, "outro": i == len(timeline) - 1} for i, (s, e, t) in enumerate(timeline)]}


def estimate_timeline(texts: list[str], lang: str) -> tuple[list[tuple[float, float, str]], float]:
    """Narration timing from word counts (about 2.6 words a second, 2.3 for Hindi) - for previews without TTS."""
    wps = 2.6 if lang == "en" else 2.3
    t, out = 0.2, []
    for x in texts:
        d = max(1.8, len(x.split()) / wps + 0.35)
        out.append((t, t + d, x))
        t += d
    return out, t + 0.6
