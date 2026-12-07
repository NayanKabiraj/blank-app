"""Render one storybook Short: narration (the same strict TTS as every style) -> timing -> painted frames (Blender, 12 fps) -> paper grade + storybook captions -> ducked music mix.
Plumbing is shared with the claymation build (compose, outro, timeline file); the look (scene code, captions, grade) is the storybook's own."""
from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

from .. import compose, config, outro
from ..claymation import build as CB
from ..cinematic3d.render import bpy_python

log = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
SCENES = HERE / "scenes"
FPS = 12
OUT_SIZE = CB.OUT_SIZE
INK_BGR = "&H001E2A3A&"          # #3A2A1E
CREAM_BOX = "&H30B4DEF0&"         # #F0DEB4 (BGR) slightly transparent: the caption sits on a paper strip
TERRA_BGR = "&H003B52B5&"         # #B5523B
FONT_FOR = {"en": "DejaVu Serif", "hi": "Noto Serif Devanagari"}


def render_size() -> tuple[int, int, int]:
    w, h = 540, 960
    s = int(os.environ.get("STORYBOOK_SAMPLES", "8"))
    if os.environ.get("STORYBOOK_PREVIEW"):
        return w // 2, h // 2, 4
    return w, h, s


def render_frames(pack: str, timeline_json: Path, frames: Path) -> None:
    py = bpy_python()
    if not py:
        raise RuntimeError("Blender (bpy) is not installed: see shorts/claymation/__init__.py")
    scene = SCENES / pack / "scene.py"
    if not scene.exists():
        raise RuntimeError(f"storybook scene not found: {scene}")
    w, h, samples = render_size()
    frames.mkdir(parents=True, exist_ok=True)
    cmd = [py, str(scene), "--", "--res", str(w), str(h), "--samples", str(samples), "--out", str(frames)]
    log.info("Rendering storybook frames: %s", " ".join(cmd[1:]))
    r = subprocess.run(cmd, env={**os.environ, "STORYBOOK_TIMELINE": str(timeline_json)}, capture_output=True, text=True)
    n = len(list(frames.glob("*.png")))
    if r.returncode != 0 or n == 0:
        raise RuntimeError(f"storybook render failed ({r.returncode}, {n} frames):\n{(r.stdout + r.stderr)[-1800:]}")
    log.info("Rendered %d storybook frames", n)


def caption_ass(spec: dict, lang: str, out: Path) -> Path:
    """Serif captions on a paper strip, the keyword in terracotta; a title line at the start."""
    W, H = OUT_SIZE["portrait"]
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: Cap,{FONT_FOR.get(lang, 'DejaVu Serif')},60,{INK_BGR},{INK_BGR},{CREAM_BOX},&H00000000,-1,0,0,0,100,100,0,0,3,16,0,2,70,70,210,1", "",
             "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for sc in spec["scenes"]:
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
        kw = (sc.get("keyword") or "").lower().strip(" .,!?\"")
        chunk = 4
        for a in range(0, len(words), chunk):
            seg = words[a:a + chunk]
            end = times[a + chunk] if a + chunk < len(words) else e
            txt = " ".join(f"{{\\c{TERRA_BGR}}}{w}{{\\c{INK_BGR}}}" if kw and w.lower().strip(" .,!?\"") in kw.split() else w for w in seg)
            lines.append(f"Dialogue: 0,{CB._ass_time(times[a])},{CB._ass_time(end)},Cap,,0,0,0,,{txt}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def caption_ass_v2(spec: dict, lang: str, out: Path, moral: str = "") -> Path:
    """Cinematic Storybook v2 captions: large sans-serif (62 px at 1080x1920), white on a dark translucent box, 5-6 words per beat, keyword in warm yellow, in the bottom safe zone;
    plus a concise moral card for the last 2.4 s of the last story scene."""
    W, H = OUT_SIZE["portrait"]
    font = {"en": "Noto Sans", "hi": "Noto Sans Devanagari"}.get(lang, "Noto Sans")
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: Cap,{font},62,&H00FFFFFF,&H00FFFFFF,&H8C140E0A,&H00000000,-1,0,0,0,100,100,0,0,3,14,0,2,60,60,200,1",
             f"Style: Moral,{font},84,&H0060D8FF,&H0060D8FF,&HB4140E0A,&H00000000,-1,0,0,0,100,100,0,0,3,26,0,5,80,80,0,1", "",
             "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for si, sc in enumerate(spec["scenes"]):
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
        kw = (sc.get("keyword") or "").lower().strip(" .,!?\"")
        chunk = 6
        for a in range(0, len(words), chunk):
            seg = words[a:a + chunk]
            end = times[a + chunk] if a + chunk < len(words) else e
            txt = " ".join(f"{{\\c&H5AD3FF&}}{w}{{\\c&HFFFFFF&}}" if kw and w.lower().strip(" .,!?\"") in kw.split() else w for w in seg)
            lines.append(f"Dialogue: 0,{CB._ass_time(times[a])},{CB._ass_time(end)},Cap,,0,0,0,,{txt}")
        if moral and si == len(spec["scenes"]) - 2:
            lines.append(f"Dialogue: 1,{CB._ass_time(max(s, e - 2.4))},{CB._ass_time(e)},Moral,,0,0,0,,{{\\an5}}MORAL\\N{moral}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def encode_v2(frames: Path, ass: Path, total: float, out: Path) -> Path:
    """12 fps painted frames -> 30 fps with frame blending (smooth motion), upscaled, a touch of grain, captions burned in."""
    W, H = OUT_SIZE["portrait"]
    vf = f"tpad=stop_mode=clone:stop_duration=3,scale={W}:{H}:flags=lanczos,framerate=fps=30,noise=alls=2:allf=t,subtitles={ass}:fontsdir=/usr/share/fonts,format=yuv420p"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.png"), "-vf", vf, "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "23", str(out)]
    subprocess.run(cmd, check=True)
    return out


def encode(frames: Path, ass: Path, total: float, out: Path) -> Path:
    """12 fps frames -> 24 fps (held twice, like page-turn animation), upscaled with a little paper grain and a warm grade, then captions."""
    W, H = OUT_SIZE["portrait"]
    vf = (f"tpad=stop_mode=clone:stop_duration=3,scale={W}:{H}:flags=lanczos,noise=alls=4:allf=t,eq=saturation=1.04:contrast=1.03,fps=24,"
          f"subtitles={ass}:fontsdir=/usr/share/fonts,format=yuv420p")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.png"), "-vf", vf, "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", str(out)]
    subprocess.run(cmd, check=True)
    return out


def build_short(script, lang: str, mood: str, work: Path) -> tuple[Path, Path]:
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    pack = (script.animation_pack or "").strip()
    script = outro.with_outro(script, lang)
    if os.environ.get("STORYBOOK_NO_VOICE"):
        # silent preview (no narration is synthesized; used only when the voice model cannot be loaded): scene times estimated at 2.6 words a second, music only
        t, timeline = 0.4, []
        for sc in script.scenes:
            d = len(sc.text.split()) / 2.6 + 0.3
            timeline.append((t, t + d, sc.text))
            t += d + 0.25
        voice_end = timeline[-1][1]
        voice = work / "voice.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{voice_end + 3:.2f}", str(voice)], check=True)
    else:
        voice, timeline, voice_end = compose._voice_track(script.scenes, lang, work, window=(config.MIN_DURATION, config.MAX_DURATION))
    total = min(config.MAX_DURATION, max(config.MIN_DURATION, voice_end + config.TAIL))
    tl = CB.write_timeline(timeline, total, lang, work)
    frames = work / "frames"
    render_frames(pack, tl, frames)
    spec = {"scenes": [{"start": s, "end": e, "text": t, "keyword": sc.keyword or ""} for sc, (s, e, t) in zip(script.scenes, timeline)]}
    moral_f = SCENES / pack / "moral.txt"
    if pack.endswith("_v2"):                          # Cinematic Storybook v2: full-bleed scenes, big sans captions, moral card
        ass = caption_ass_v2(spec, lang, work / "captions.ass", moral_f.read_text(encoding="utf-8").strip() if moral_f.exists() else "")
        encode_v2(frames, ass, total, work / "video.mp4")
    else:
        ass = caption_ass(spec, lang, work / "captions.ass")
        encode(frames, ass, total, work / "video.mp4")
    thumb = CB.thumb_frame(frames, timeline, 5)
    out = work / f"storybook_{lang}.mp4"
    compose._mix(work, voice, total, mood if mood in CB.MOODS else "calm", out)
    return out, thumb
