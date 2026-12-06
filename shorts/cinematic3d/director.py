"""The director layer: narration timeline -> shot list. Pure Python (no Blender).

For every narration scene it decides the length (the narration's own), the camera grammar and layout (from the video's look, never the same two in a row), the text callouts and avatar poses on the
WORDS of the narration (so the picture lands when the voice does), and the transition into the next scene. The look is unique per video (styles.compose_look + the ledger)."""
from __future__ import annotations

import re
from pathlib import Path

from . import HISTORY, audio, styles

OUT_SIZE = (1080, 1920)         # delivery size of a Short
RENDER_SIZE = (540, 960)        # what Blender renders (scaled 2x by FFmpeg: hardware-friendly, see README)
FPS = 24


def _pose_for(text: str) -> str:
    t = text.lower()
    if "?" in t:
        return "think"
    if re.search(r"look|see|here|this|that|watch", t):
        return "point"
    return "present"


def scene_spec(i: int, scene_text: str, start: float, end: float, look: dict, family: str, topic: str, keyword: str = "", headline: str = "", demo: str | None = None,
               narration_wav: Path | None = None, fps: int = FPS, size: tuple[int, int] = RENDER_SIZE, samples: int = 16, avatar: bool = True, callouts: list[dict] | None = None) -> dict:
    """One scene's spec for blender/render_scene.py. `callouts` = [{"phrase": words of the narration, "text": on-screen text, "pose": optional}] timed on the words;
    without them, the keyword (or the headline) is shown when it is spoken."""
    dur = round(end - start, 3)
    beats = []
    if callouts is None:
        phrase = keyword or ""
        callouts = [{"phrase": phrase, "text": (headline or keyword).upper()}] if phrase and (headline or keyword) else []
    for c in callouts:
        if "t" in c:                       # an explicit time (seconds into the scene), e.g. a plan scene start
            t = float(c["t"])
        else:
            try:
                t = audio.find_phrase_time(scene_text, c["phrase"], 0.0, dur)
            except ValueError:
                continue
        beats.append({"t": round(t, 2), "kind": "text", "text": c["text"], "hold": c.get("hold", 2.0)})
        beats.append({"t": round(max(0.0, t - 0.1), 2), "kind": "pose", "pose": c.get("pose") or _pose_for(scene_text)})
    beats.sort(key=lambda b: b["t"])
    spec = {"family": family, "topic": topic, "fps": fps, "duration": dur, "size": list(size), "out_size": list(OUT_SIZE), "samples": samples, "avatar": avatar, "glow": 0.3,
            "look": {"palette": look["palette"], "lighting": look["lighting"], "camera": look["cameras"][i % len(look["cameras"])], "layout": look["layouts"][i % len(look["layouts"])],
                     "fx": look["fx"], "seed": look["seed"] + i * 101},
            "beats": beats, "text": scene_text}
    if demo:
        spec["demo"] = demo
    if narration_wav is not None:
        frames = int(round(dur * fps)) + 1
        spec["narration"] = {"envelope": audio.envelope(narration_wav, fps, frames, start=-start if start else 0.0)}
    return spec


def plan_video(topic: str, niche: str, timeline: list[tuple[float, float, str]], history_path: Path = HISTORY, seed: int | None = None) -> dict:
    """The look and the shot skeleton for a whole video."""
    family = styles.pick_style(topic, niche, [t for _, _, t in timeline])
    look = styles.compose_look(topic, family, len(timeline), styles.load_history(history_path), seed)
    return {"family": family, "look": look, "scenes": [{"i": i, "start": s, "end": e, "text": t, "camera": look["cameras"][i], "layout": look["layouts"][i]} for i, (s, e, t) in enumerate(timeline)],
            "transitions": look["transitions"]}
