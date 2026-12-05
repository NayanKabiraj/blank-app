"""Render one Paper UI Short or documentary: narration (the same strict TTS as every style) -> timing -> scene.html drawn frame by frame by render.cjs -> ducked music mix.
Mirrors `shorts/stockreel/build.py`; the captions are drawn inside the picture (word by word), so nothing is burned afterwards."""
from __future__ import annotations

import json
import logging
import subprocess
from pathlib import Path

from .. import compose, config, outro

log = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
MOODS = {"calm", "upbeat", "dramatic", "inspiring", "mysterious"}


def make_spec(scenes, timeline, total: float, lang: str, layout: str, fps: int, chapter_of: dict[int, str] | None = None, hook_text: str = "") -> dict:
    """The cfg for scene.html: one entry per narration scene (the last is the closing-line scene)."""
    out = []
    n = len(scenes)
    for i, (sc, (s, e, text)) in enumerate(zip(scenes, timeline)):
        g = sc.graphic
        last = i == n - 1 and outro.OUTRO_KEYWORD[lang] in sc.text.lower()
        if last:
            kind, head, cap, items, values, prop, ans = "cta", outro.OUTRO_HEADLINE[lang], "", [], [], None, None
        elif g is None:
            kind, head, cap, items, values, prop, ans = ("hook" if i == 0 else "keyword"), ((hook_text if i == 0 else "") or sc.keyword or " ".join(sc.text.split()[:4])), "", [], [], None, None
        else:
            kind, head, cap, items, values, prop, ans = g.kind, g.headline, g.caption, list(g.items), list(g.values), g.prop, g.answer
        out.append({"start": round(s, 3), "end": round(e, 3), "text": text, "kind": kind, "headline": head, "caption": cap, "items": items, "values": values,
                    "prop": prop, "answer": ans, "source": "" if last or g is None else (g.source or ""), "keyword": "" if last else (sc.keyword or ""), "outro": last, "chapter": (chapter_of or {}).get(i, "")})
    w, h = (1920, 1080) if layout == "landscape" else (1080, 1920)
    return {"width": w, "height": h, "fps": fps, "total": round(total, 3), "lang": lang, "layout": layout, "scenes": out, "workers": 3}


def render(spec: dict, out: Path, work: Path) -> Path:
    cfg = work / "paperui.json"
    cfg.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["node", str(HERE / "render.cjs"), str(cfg), str(out)], capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(f"paperui render failed ({r.returncode}):\n{(r.stdout + r.stderr)[-1800:]}")
    return out


def _frame(spec: dict, at: float, out: Path, work: Path) -> Path:
    """One clean frame (no caption, no progress bar) of the scene playing at second `at`, for the thumbnail."""
    cfg = work / "paperui_thumb.json"
    cfg.write_text(json.dumps({**spec, "still": max(0.3, at), "thumb": True}, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["node", str(HERE / "render.cjs"), str(cfg), str(out)], capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(f"paperui thumbnail frame failed ({r.returncode}):\n{(r.stdout + r.stderr)[-1200:]}")
    return out


def build_short(script, lang: str, mood: str, work: Path) -> tuple[Path, Path]:
    """Returns (video path, a frame picked for the thumbnail)."""
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    script = outro.with_outro(script, lang)
    voice, timeline, voice_end = compose._voice_track(script.scenes, lang, work, window=(config.MIN_DURATION, config.MAX_DURATION))
    total = min(config.MAX_DURATION, max(config.MIN_DURATION, voice_end + config.TAIL))
    spec = make_spec(script.scenes, timeline, total, lang, "portrait", 30, None, script.hook_text)
    render(spec, work / "video.mp4", work)
    k = min(len(timeline) - 2, max(0, next((i for i, sc in enumerate(spec["scenes"]) if sc["kind"] == "stat"), 3)))   # the stat card if there is one, else an early content card
    thumb = _frame(spec, timeline[k][1] - 0.3, work / "thumb_frame.png", work)
    out = work / f"paperui_{lang}.mp4"
    compose._mix(work, voice, total, mood if mood in MOODS else "inspiring", out)
    return out, thumb


def build_documentary(script, lang: str, mood: str, work: Path) -> tuple[Path, list[tuple[str, float]], Path]:
    """Returns (video path, chapters, a thumbnail frame). 1920x1080, DOC_FPS."""
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    script = outro.with_outro(script, lang)
    scenes, starts, chapter_of, n = script.scenes, {}, {}, 0
    for ch in script.chapters:
        starts[n] = ch.title
        for k in range(len(ch.scenes)):
            chapter_of[n + k] = ch.title
        n += len(ch.scenes)
    voice, timeline, voice_end = compose._voice_track(scenes, lang, work, chapter_starts=frozenset(starts), style="documentary")
    total = voice_end + 3.0
    spec = make_spec(scenes, timeline, total, lang, "landscape", config.DOC_FPS, chapter_of)
    render(spec, work / "video.mp4", work)
    thumb = _frame(spec, timeline[min(1, len(timeline) - 2)][1] - 0.3 if len(timeline) > 1 else 5.0, work / "thumb_frame.png", work)
    out = work / f"paperui_documentary_{lang}.mp4"
    compose._mix(work, voice, total, mood if mood in MOODS else "calm", out, lufs=-16, music_volume=0.22)
    chapters = [(title, 0.0 if i == 0 else timeline[i][0]) for i, title in sorted(starts.items())]
    return out, chapters, thumb
