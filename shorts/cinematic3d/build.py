"""Plan -> narration (the existing strict TTS) -> shot list -> Blender scenes -> FFmpeg composition -> checks. Never uploads: publishing stays a manual, explicit step (like shorts.cinematic).

    python -m shorts.cinematic3d.run --plan-file plan.json --lang en --preview     # contact sheet of every scene in seconds
    python -m shorts.cinematic3d.run --plan-file plan.json --lang en               # final render + checks + report

The narration comes from `compose._voice_track` (so the timing is the channel's real timing); the picture is synchronised to it: scene lengths are the narration's, callouts and poses land on the words, the
avatar's mouth follows the voice level."""
from __future__ import annotations

import json
import logging
import shutil
import subprocess
import time
from pathlib import Path

from . import HISTORY, director, quality, render, styles, transitions
from .. import compose, config, outro

log = logging.getLogger("shorts.cinematic3d")
PLAN_NICHE_DEFAULT = ""


def contact_sheet(clips: list[Path], out: Path, cols: int = 4) -> Path:
    imgs = []
    for c in clips:
        for f in sorted((c.parent / "frames").glob("f_*.png"))[::3][:2]:
            imgs.append(f)
    if not imgs:
        return out
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i", str(imgs[0].parent / "f_*.png"), "-vf", f"scale=160:-1,tile={cols}x2", "-frames:v", "1", str(out)], check=False)
    return out


def build(script, lang: str, topic: str, niche: str, work: Path, preview: bool = False, mood: str = "inspiring", demo_for_scene: dict | None = None) -> dict:
    """Returns the report dict (also written to work/report.json)."""
    work = work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    script = outro.with_outro(script, lang)
    voice, timeline, voice_end = compose._voice_track(script.scenes, lang, work, window=(config.MIN_DURATION, config.MAX_DURATION))
    total = min(config.MAX_DURATION, max(config.MIN_DURATION, voice_end + config.TAIL))
    vplan = director.plan_video(topic, niche, timeline)
    look, family = vplan["look"], vplan["family"]
    clips, durs, errors, infos = [], [], [], []
    for i, (sc, (s, e, text)) in enumerate(zip(script.scenes, timeline)):
        # each scene lasts until the next one starts, so the voice and the picture stay locked and the cuts overlap by the transition
        end = timeline[i + 1][0] if i + 1 < len(timeline) else total
        g = sc.graphic
        spec = director.scene_spec(i, text, s, end + (0.4 if i + 1 < len(timeline) else 0.0), look, family, topic, sc.keyword or "", (g.headline if g else ""), (demo_for_scene or {}).get(i), voice)
        sdir = work / f"scene_{i:02d}"
        sdir.mkdir(exist_ok=True)
        sp = sdir / "spec.json"
        sp.write_text(json.dumps(spec), encoding="utf-8")
        try:
            info = render.render_frames(sp, sdir / "frames", preview=preview)
            infos.append(info)
            clip = render.frames_to_clip(sdir / "frames", sdir / "clip.mp4", spec["fps"], tuple(spec["out_size"]), 6 if preview else 1, spec["glow"])
            clips.append(clip)
            durs.append(spec["duration"])
        except Exception as exc:  # noqa: BLE001
            errors.append(f"scene {i}: {str(exc)[-300:]}")
            log.error("scene %d failed: %s", i, exc)
    report = {"topic": topic, "lang": lang, "family": family, "look": look, "preview": preview, "render_infos": infos, "errors": errors, "seconds": round(time.time() - t0, 1)}
    if preview or errors or not clips:
        (work / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        return report
    silent = work / "video.mp4"
    names = vplan["transitions"]
    transitions.join(clips, durs, names, silent, 0.4, director.FPS)
    out = work / f"cinematic3d_{lang}.mp4"
    compose._mix(work, voice, total, mood, out)
    qc = quality.run_checks(out, {"width": director.OUT_SIZE[0], "height": director.OUT_SIZE[1], "duration": total, "fps": director.FPS, "tolerance": 0.5}, look["signature"], styles.load_history(HISTORY),
                            None, None, None, errors)
    report.update({"video": str(out), "quality": qc})
    (work / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report
