"""Render one anidoodle chalkboard Short: narration (the same TTS as every style, so the voices stay strict) -> cue times -> timing.json -> the film rendered by the
engine (headless Chromium, frame by frame) -> burned captions -> ducked music mix. The film reads its timing from timing.json, so the picture follows the voice."""
from __future__ import annotations

import logging
import shutil
import subprocess
from pathlib import Path

from .. import compose, config, outro
from ..director import build as dbuild
from ..stockreel import render as sr
from . import engine

log = logging.getLogger(__name__)
MOODS = {"calm", "upbeat", "dramatic", "inspiring", "mysterious"}


def _burn_captions(video_in: Path, srt_path: Path, out: Path, work: Path) -> None:
    """Captions at the BOTTOM of the board (the art zone ends at y 1540). The stock/line-art captions sit mid-screen; here they must not cover the chalk."""
    style = ("FontName=Kalam,Fontsize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
             "BorderStyle=1,Outline=3,Shadow=0,Bold=1,Alignment=2,MarginV=38")
    sr._run(["ffmpeg", "-y", "-loglevel", "error", "-i", video_in.name,
             "-vf", f"subtitles={srt_path.name}:fontsdir={sr.FONT_DIR}:force_style='{style}'",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], cwd=work)


def build_short(script, lang: str, mood: str, work: Path, film_id: str) -> tuple[Path, Path]:
    """Returns (video path, a frame picked for the thumbnail)."""
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    script = outro.with_outro(script, lang)
    voice, timeline, voice_end = compose._voice_track(script.scenes, lang, work, window=(config.MIN_DURATION, config.MAX_DURATION))
    total = min(config.MAX_DURATION, max(config.MIN_DURATION, voice_end + config.TAIL))
    engine.stage(film_id, engine.make_timing(timeline, total, lang))
    silent = work / "silent.mp4"
    engine.render(film_id, silent)
    chunks = dbuild.caption_chunks({"captions": {"maximumWordsPerCaption": 5}, "scenes": [
        {"narration": {"text": sc.text, "startSeconds": s, "endSeconds": e}} for sc, (s, e, _t) in zip(script.scenes, timeline)]}, lang)
    srt = work / "captions.srt"
    dbuild.srt(chunks, srt)
    _burn_captions(silent, srt, work / "video.mp4", work)
    thumb_frame = work / "thumb_frame.png"
    at = max(0.5, timeline[-2][1] - 0.15) if len(timeline) > 1 else total * 0.7          # the end of the last content scene: the finished board
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{at:.2f}", "-i", str(silent), "-frames:v", "1", str(thumb_frame)], check=True)
    out = work / f"anidoodle_{lang}.mp4"
    compose._mix(work, voice, total, mood if mood in MOODS else "inspiring", out)
    return out, thumb_frame
