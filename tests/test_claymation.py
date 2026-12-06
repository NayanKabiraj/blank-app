"""Claymation format (CLAUDE.md rule 39): authored scene packs, plan validation, captions, encode, deferred history. Blender itself is only exercised by the props smoke test (skipped without bpy)."""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from shorts import claymation, config
from shorts.claymation import build, run as clay_run
from shorts.plan import Plan, validate

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = shutil.which("ffmpeg") is not None


def test_scene_pack_exists():
    assert claymation.pack_exists("goldfish_memory")
    assert not claymation.pack_exists("no_such_scene") and not claymation.pack_exists("")


def test_plan_accepts_a_clay_scene_as_animation_pack():
    d = json.loads((ROOT / "shorts/examples/paperui_sample_plan.json").read_text(encoding="utf-8"))
    d["english"]["animation_pack"] = "goldfish_memory"
    if d.get("hindi"):
        d["hindi"]["animation_pack"] = "goldfish_memory"
    problems = validate(Plan.model_validate(d))
    assert not [p for p in problems if "animation_pack" in p or "paperui" in p], problems
    d["english"]["animation_pack"] = "no_such_scene"
    assert any("animation" in p for p in validate(Plan.model_validate(d)))


def test_timeline_json_and_thumbnail_frame(tmp_path):
    tl = [(0.4, 4.8, "a"), (5.1, 11.2, "b"), (11.4, 16.0, "c"), (16.2, 24.4, "d"), (24.7, 30.3, "e")]
    p = build.write_timeline(tl, 31.0, "en", tmp_path)
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["total"] == 31.0 and d["timeline"][3] == [16.2, 24.4, "d"] and d["lang"] == "en"
    frames = tmp_path / "frames"
    frames.mkdir()
    for i in range(1, 400):
        (frames / f"{i:04d}.png").write_bytes(b"x")
    assert build.thumb_frame(frames, tl).name == f"{int(round((24.4 - 0.4) * 12)) + 1:04d}.png"


def test_caption_ass_has_valid_fields_and_highlights_the_keyword(tmp_path):
    spec = {"scenes": [{"start": 0.4, "end": 4.8, "text": "Do goldfish really remember things for only three seconds", "keyword": "goldfish", "outro": False}]}
    ass = build.caption_ass(spec, "en", tmp_path / "c.ass").read_text(encoding="utf-8")
    assert "MarginL, MarginR, MarginV, Effect, Text" in ass
    line = next(l for l in ass.splitlines() if l.startswith("Dialogue"))
    assert len(line.split(",", 9)) == 10 and "&H4A69D9&" in line and line.split(",", 9)[1] == "0:00:00.40"


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg missing")
def test_encode_holds_the_last_frame_and_burns_captions(tmp_path):
    frames = tmp_path / "frames"
    frames.mkdir()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=90x160:rate=12:duration=2", str(frames / "%04d.png")], check=True)
    ass = build.caption_ass({"scenes": [{"start": 0.2, "end": 1.5, "text": "hello clay world", "keyword": "clay", "outro": False}]}, "en", tmp_path / "c.ass")
    out = build.encode(frames, ass, 3.0, "portrait", tmp_path / "v.mp4")       # the scene is 2 s long, the voice 3 s: the last frame is held
    from shorts.cinematic3d import quality
    info = quality.probe(out)
    assert (info["width"], info["height"], info["fps"]) == (1080, 1920, 24.0) and abs(info["duration"] - 3.0) < 0.1


def test_history_is_written_once_from_the_per_language_results(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config, "HISTORY_FILE", tmp_path / "data" / "history.json")
    d = json.loads((ROOT / "shorts/examples/paperui_sample_plan.json").read_text(encoding="utf-8"))
    for lang in ("en", "hi"):
        out = tmp_path / "results" / f"videos-1-{lang}" / "output_claymation"
        out.mkdir(parents=True)
        (out / "plan.json").write_text(json.dumps(d), encoding="utf-8")
        (out / "result.json").write_text(json.dumps({lang: {"file": f"x_{lang}.mp4", "engine": "claymation"}}), encoding="utf-8")
    assert clay_run.history_from(str(tmp_path / "results")) == 0
    hist = json.loads(config.HISTORY_FILE.read_text(encoding="utf-8"))
    assert len(hist) == 1 and set(hist[0]["videos"]) == {"en", "hi"} and hist[0]["engine"] == "claymation"


@pytest.mark.skipif(importlib.util.find_spec("bpy") is None, reason="bpy not installed")
def test_every_prop_builds_in_blender():
    sys.path.insert(0, str(ROOT / ".claude/skills/blender-claymation/scripts"))
    sys.path.insert(0, str(ROOT / "shorts/claymation"))
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import props as P
    P.fish("f"); P.clock("c", (0, 0, 0)); P.speech_bubble("s", (0, 0, 0)); P.magnifier("m", (0, 0, 0)); P.heart("h", (0, 0, 0)); P.bell("b", (0, 0, 0))
    P.megaphone("g", (0, 0, 0)); P.podium("p", (0, 0, 0)); P.car("k", (0, 0, 0)); P.face_card("x", (0, 0, 0)); P.question_mark("q", (0, 0, 0))
    assert len(bpy.data.objects) > 40
