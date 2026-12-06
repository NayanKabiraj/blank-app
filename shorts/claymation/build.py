"""Render one claymation Short: narration (the same strict TTS as every style) -> timing -> clay frames (Blender, 12 fps on twos) -> grain + vignette + word captions -> ducked music mix.
Mirrors `shorts/paperui/build.py`; here the captions are burned in afterwards (ASS through libass, full Indic shaping), because Blender draws no captions."""
from __future__ import annotations

import json
import logging
import math
import os
import re
import subprocess
from pathlib import Path

from .. import compose, config, outro
from ..cinematic3d.render import bpy_python
from ..paperui import build as paper

log = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
FPS = 12                                     # stop motion "on twos": the whole point of the format and why it is cheap to render
SIZES = {"portrait": (540, 960), "landscape": (960, 540)}
OUT_SIZE = {"portrait": (1080, 1920), "landscape": (1920, 1080)}
TERRACOTTA_BGR = "&H4A69D9&"                 # ASS colours are BGR: #D9694A, the keyword colour of the channel
FONT_FOR = {"en": "Noto Sans", "hi": "Noto Sans Devanagari"}


def render_size(layout: str) -> tuple[int, int, int]:
    """(width, height, samples). CLAY_PREVIEW=1 renders at a quarter of the pixels and 4 samples for pipeline tests."""
    w, h = SIZES[layout]
    s = int(os.environ.get("CLAY_SAMPLES", "16"))
    if os.environ.get("CLAY_PREVIEW"):
        return w // 2, h // 2, 4
    return w, h, s


def make_cfg(scenes, timeline, total: float, lang: str, hook_text: str = "", layout: str = "portrait") -> dict:
    spec = paper.make_spec(scenes, timeline, total, lang, layout, FPS, None, hook_text)
    spec["layout"] = layout
    return spec


def render_frames(cfg: dict, frames: Path, work: Path) -> None:
    py = bpy_python()
    if not py:
        raise RuntimeError("Blender (bpy) is not installed: pip install bpy==5.2.5 on Python 3.13 or set CINEMATIC3D_PYTHON (see shorts/claymation/__init__.py)")
    cfg_path = work / "clay_cfg.json"
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    w, h, samples = render_size(cfg["layout"])
    frames.mkdir(parents=True, exist_ok=True)
    cmd = [py, str(HERE / "scene.py"), "--", "--res", str(w), str(h), "--samples", str(samples), "--out", str(frames)]
    log.info("Rendering clay frames: %s", " ".join(cmd[-8:]))
    r = subprocess.run(cmd, env={**os.environ, "CLAY_CFG": str(cfg_path)}, capture_output=True, text=True)
    n = len(list(frames.glob("*.png")))
    if r.returncode != 0 or n == 0:
        raise RuntimeError(f"claymation render failed ({r.returncode}, {n} frames):\n{(r.stdout + r.stderr)[-1800:]}")
    log.info("Rendered %d clay frames", n)


def _ass_time(t: float) -> str:
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def caption_ass(spec: dict, lang: str, out: Path, layout: str = "portrait") -> Path:
    """Word-by-word captions: each narration scene is cut into chunks of 3-4 words shown across the scene, the keyword in terracotta. Word times are spread by character count (the TTS gives no per-word times)."""
    W, H = OUT_SIZE[layout]
    size = 62 if layout == "portrait" else 54
    margin_v = 250 if layout == "portrait" else 70
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: Cap,{FONT_FOR.get(lang, 'Noto Sans')},{size},&H00FFFFFF,&H00FFFFFF,&H5A101010,&HB4101010,-1,0,0,0,100,100,0,0,3,10,0,2,60,60,{margin_v},1", "",
             "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for sc in spec["scenes"]:
        if sc.get("outro"):
            words = sc["text"].split()
        else:
            words = sc["text"].split()
        if not words:
            continue
        s, e = sc["start"], max(sc["end"], sc["start"] + 0.5)
        weights = [max(2, len(w)) for w in words]
        tot = sum(weights)
        t, times = s, []
        for w, wt in zip(words, weights):
            times.append(t)
            t += (e - s) * wt / tot
        kw = (sc.get("keyword") or "").lower().strip(" .,!?")
        chunk = 4 if layout == "portrait" else 7
        for a in range(0, len(words), chunk):
            seg = words[a:a + chunk]
            end = times[a + chunk] if a + chunk < len(words) else e
            txt = " ".join(f"{{\\c{TERRACOTTA_BGR}}}{w}{{\\c&HFFFFFF&}}" if kw and w.lower().strip(" .,!?") in kw.split() else w for w in seg)
            lines.append(f"Dialogue: 0,{_ass_time(times[a])},{_ass_time(end)},Cap,,0,0,0,,{txt}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def encode(frames: Path, ass: Path, total: float, layout: str, out: Path) -> Path:
    """12 fps frames -> 24 fps (every frame held twice, like a real stop-motion edit), upscaled, with film grain, vignette and captions. No audio yet."""
    W, H = OUT_SIZE[layout]
    vf = f"scale={W}:{H}:flags=lanczos,noise=alls=3:allf=t,vignette=angle=PI/6,fps=24,subtitles={ass}:fontsdir=/usr/share/fonts,format=yuv420p"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.png"), "-vf", vf, "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", str(out)]
    subprocess.run(cmd, check=True)
    return out


def _thumb_frame(frames: Path, spec: dict, work: Path, layout: str) -> Path:
    """A clean clay frame (no captions) for the thumbnail: the stat card if there is one, else an early content card, late in its scene so everything has popped in."""
    k = next((i for i, sc in enumerate(spec["scenes"]) if sc["kind"] == "stat"), min(3, len(spec["scenes"]) - 2))
    sc = spec["scenes"][max(0, k)]
    f = min(len(list(frames.glob("*.png"))), int(round((sc["end"] - 0.4) * FPS)) + 1)
    src = frames / f"{f:04d}.png"
    return src


def build_short(script, lang: str, mood: str, work: Path) -> tuple[Path, Path]:
    """Returns (video path, a frame picked for the thumbnail)."""
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    script = outro.with_outro(script, lang)
    voice, timeline, voice_end = compose._voice_track(script.scenes, lang, work, window=(config.MIN_DURATION, config.MAX_DURATION))
    total = min(config.MAX_DURATION, max(config.MIN_DURATION, voice_end + config.TAIL))
    spec = make_cfg(script.scenes, timeline, total, lang, script.hook_text, "portrait")
    frames = work / "frames"
    render_frames(spec, frames, work)
    ass = caption_ass(spec, lang, work / "captions.ass")
    encode(frames, ass, total, "portrait", work / "video.mp4")
    thumb = _thumb_frame(frames, spec, work, "portrait")
    out = work / f"claymation_{lang}.mp4"
    compose._mix(work, voice, total, mood if mood in paper.MOODS else "inspiring", out)
    return out, thumb
