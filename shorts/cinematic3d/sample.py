"""The reference sample: one 10-second cinematic explainer scene ("Why do we have seasons?") made from scratch with this engine, synchronised to an existing narration WAV, rendered, composed with FFmpeg
and validated by quality.run_checks. It is the end-to-end demonstration that the system works, not a template: the set is a purpose-built 3D demonstration (Sun, tilted Earth on its orbit, drawn axis).

    python -m shorts.cinematic3d.sample --narration l_all.wav --text "Earth's seasons ..." --out dir [--preview] [--samples 16]

The narration WAV already exists (the channel's TTS); this program never synthesises speech, it only reads the file."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import audio, director, quality, render, styles

FPS = 24
DURATION = 10.0
TOPICS = {
    "seasons": {
        "title": "Why do we have seasons?", "niche": "Space & Universe", "demo": "seasons", "camera": "orbit_dolly", "layout": None,
        "text": "Earth's seasons aren't about distance from the Sun. It's the tilt. When your half of the planet leans towards the Sun, its light hits more directly, and summer begins.",
        "callouts": [{"phrase": "distance", "text": "NOT\nDISTANCE", "pose": "present", "hold": 1.6},
                     {"phrase": "tilt", "text": "23.4° TILT", "pose": "point", "hold": 2.0},
                     {"phrase": "summer", "text": "DIRECT LIGHT\n= SUMMER", "pose": "present", "hold": 2.0}]},
    "pythagoras": {
        "title": "Why does the Pythagorean theorem work?", "niche": "Maths Explained", "demo": "pythagoras", "camera": "orbit_dolly", "layout": "subject_center",
        "text": "Three squared plus four squared equals five squared. That's Pythagoras. In any right triangle, the two small squares exactly fill the big one.",
        "callouts": [{"phrase": "equals", "text": "3² + 4² = 5²", "pose": "point", "hold": 1.8},
                     {"phrase": "Pythagoras", "text": "a² + b² = c²", "pose": "present", "hold": 1.8},
                     {"phrase": "fill", "text": "9 + 16 = 25", "pose": "present", "hold": 2.2}]},
}
TOPICS["arch"] = {"title": "How an arch holds itself up", "niche": "architecture", "demo": "arch", "camera": "parallax_slide", "layout": "subject_center", "text": "", "callouts": []}
TEXT = TOPICS["seasons"]["text"]
CALLOUTS = TOPICS["seasons"]["callouts"]


ARCH_CALLOUTS = {2: ("VOUSSOIRS", "present"), 3: ("WEIGHT\nBECOMES SQUEEZE", "point"), 4: ("THRUST", "point"), 5: ("WHERE DOES\nIT GO?", "think"), 6: ("SUPPORTS\nRESIST IT", "present"), 7: ("NEIGHBOURS\nCANCEL", "present"), 8: ("KEYSTONE?", "think"), 9: ("THANKS FOR\nWATCHING", "wave")}


def arch_from_timeline(timeline: Path) -> tuple[str, list[dict], dict, float]:
    """Narration text, callouts and animation phases from a Paper UI work file (work_en/paperui.json): scene starts drive the shot."""
    d = json.loads(Path(timeline).read_text(encoding="utf-8"))
    sc = d["scenes"]
    text = " ".join(x["text"] for x in sc)
    calls = [{"t": round(sc[i]["start"], 2), "text": t, "pose": pose, "hold": round(sc[i]["end"] - sc[i]["start"] - 0.3, 2)} for i, (t, pose) in ARCH_CALLOUTS.items()]
    ph = {"blocks": sc[2]["start"], "squeeze": sc[3]["start"], "thrust": sc[4]["start"], "ask": sc[5]["start"], "flat": sc[6]["start"], "arcade": sc[7]["start"], "key": sc[8]["start"], "end": sc[9]["start"]}
    return text, calls, ph, float(d["total"])


def build_spec(narration: Path, text: str | None = None, samples: int = 16, size=(540, 960), seed: int = 20261206, history_path: Path | None = None, topic: str = "seasons", fast: bool = False, timeline: Path | None = None) -> dict:
    t = dict(TOPICS[topic])
    duration, phases = DURATION, None
    if topic == "arch":
        if timeline is None:
            raise SystemExit("--timeline (work_en/paperui.json) is required for the arch topic")
        t["text"], t["callouts"], phases, _ = arch_from_timeline(timeline)
        duration = round(audio.duration(narration), 2)
    text = text or t["text"]
    span = audio.speech_span(narration)
    plan = director.plan_video(t["title"], t["niche"], [(0.0, duration, text)], history_path or Path("/nonexistent"), seed)
    spec = director.scene_spec(0, text, 0.0, duration, plan["look"], plan["family"], t["title"], demo=t["demo"], narration_wav=narration, size=size, samples=samples, callouts=t["callouts"])
    spec["look"]["camera"] = t["camera"]
    if t["layout"]:
        spec["look"]["layout"] = t["layout"]
    spec["narration_span"] = span
    spec["fast"] = fast
    if phases:
        spec["phases"] = phases
    return spec


def compose_final(clip: Path, narration: Path, out: Path, duration: float = DURATION) -> None:
    """Picture + the existing narration (padded/trimmed to the scene length) + a quiet synthesized bed from the channel's music module when available."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-i", str(narration), "-filter_complex", f"[1:a]aresample=44100,apad=whole_dur={duration},atrim=0:{duration},loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-t", str(duration), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--narration", required=True)
    ap.add_argument("--no-avatar", action="store_true", help="render without the cartoon presenter")
    ap.add_argument("--text", default=None)
    ap.add_argument("--timeline", default=None, help="arch topic: the Paper UI work file work_en/paperui.json whose scene starts drive the animation")
    ap.add_argument("--topic", default="seasons", choices=sorted(TOPICS))
    ap.add_argument("--fast", action="store_true", help="render every 2nd frame at 8 samples with lighter light paths; FFmpeg interpolates back to 24 fps")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--reuse-frames", action="store_true", help="skip Blender, re-encode and re-check the frames already in OUT/frames")
    ap.add_argument("--samples", type=int, default=16)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    spec = build_spec(Path(a.narration), a.text, a.samples, topic=a.topic, fast=a.fast, timeline=Path(a.timeline) if a.timeline else None)
    if a.no_avatar:
        spec["avatar"] = False
    sp = out / "spec.json"
    sp.write_text(json.dumps(spec), encoding="utf-8")
    t0 = time.time()
    info = {"reused": True} if a.reuse_frames else render.render_frames(sp, out / "frames", preview=a.preview)
    clip = render.frames_to_clip(out / "frames", out / ("preview.mp4" if a.preview else "clip.mp4"), spec["fps"], tuple(spec["out_size"]), 6 if a.preview else (2 if a.fast else 1), spec["glow"], interpolate=a.fast and not a.preview)
    print(json.dumps({"render": info, "seconds": round(time.time() - t0, 1)}))
    if a.preview:
        return 0
    final = out / "cinematic_sample.mp4"
    compose_final(clip, Path(a.narration), final, spec["duration"])
    narr_start = spec["narration_span"][0]
    # authored callout pop-ins are planned visual events, like cuts: they are not animation glitches
    planned_pops = [int(b["t"] * FPS) for b in spec.get("beats", []) if b.get("kind") == "text"] + [int((b["t"] + b.get("hold", 2.0)) * FPS) for b in spec.get("beats", []) if b.get("kind") == "text"]
    rep = quality.run_checks(final, {"width": 1080, "height": 1920, "duration": spec["duration"], "fps": FPS, "tolerance": 0.15}, spec["look"]["camera"] + "|" + spec["look"]["layout"], [], [0.0], [0.0], planned_pops, [], cut_window=5)
    (out / "quality.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    for c in rep["checks"]:
        print(("PASS " if c["ok"] else "FAIL ") + c["name"] + ": " + c["detail"])
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
