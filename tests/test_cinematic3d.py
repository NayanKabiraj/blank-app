"""Cinematic 3D engine (6 Dec 2026): style families, look uniqueness, narration timing, transitions graph, quality checks on synthetic clips. Blender itself is only exercised by the bpy smoke test, which is skipped when bpy is not installed."""
import importlib.util
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest

from shorts.cinematic3d import audio, quality, styles, transitions

FFMPEG = shutil.which("ffmpeg") is not None


def test_family_by_topic_and_niche():
    assert styles.pick_style("Why do we have seasons?", "Space & Universe", []) == "space"
    assert styles.pick_style("Does cracking knuckles cause arthritis?", "Myth Busters", []) == "myth"
    assert styles.pick_style("How a CPU works", "How Tech Works", []) == "technology"
    assert styles.pick_style("How a processor works", "", ["the circuit and the chip"]) == "technology"


def test_compose_look_is_deterministic_and_varied():
    a = styles.compose_look("Why seasons", "space", 5, [], 1)
    b = styles.compose_look("Why seasons", "space", 5, [], 1)
    assert a == b
    assert all(x != y for x, y in zip(a["cameras"], a["cameras"][1:]))
    assert all(x != y for x, y in zip(a["layouts"], a["layouts"][1:]))
    assert len(a["transitions"]) == 4


def test_look_never_repeats_a_remembered_signature():
    hist = []
    sigs = set()
    for i in range(30):
        look = styles.compose_look("same topic", "science", 4, hist, 1)
        assert look["signature"] not in sigs
        sigs.add(look["signature"])
        hist.append({"signature": look["signature"], "topic": "same topic"})


def test_phrase_timing_is_inside_the_scene():
    t = audio.find_phrase_time("The tilt of the Earth causes summer", "summer", 2.0, 6.0)
    assert 2.0 <= t <= 6.0
    assert t > audio.find_phrase_time("The tilt of the Earth causes summer", "tilt", 2.0, 6.0)


def test_transition_graph_offsets():
    g, total = transitions.graph([3.0, 3.0, 4.0], ["fade", "wipeleft"], 0.4)
    assert total == pytest.approx(9.2)
    assert "offset=2.600" in g and "offset=5.200" in g and g.endswith("[v]")
    g2, _ = transitions.graph([3.0, 3.0], ["not-a-real-one"], 0.4)
    assert "transition=fade" in g2


def test_smoothness_flags_a_jump_but_not_a_planned_cut():
    d = [1.0] * 20
    d[10] = 40.0
    assert quality.smoothness(d)["jumps"] == [10]
    assert quality.smoothness(d, cuts=[10])["jumps"] == []


def test_repetition_and_sync():
    assert quality.repetition("a|b", [{"signature": "a|b", "topic": "old"}]) == "old"
    assert quality.repetition("x", [{"signature": "y"}]) is None
    assert quality.sync_error([0, 3.0], [0, 3.05]) == pytest.approx(0.05)


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg missing")
def test_run_checks_on_a_synthetic_clip(tmp_path: Path):
    clip = tmp_path / "t.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=270x480:rate=24:duration=2", "-pix_fmt", "yuv420p", str(clip)], check=True)
    rep = quality.run_checks(clip, {"width": 270, "height": 480, "duration": 2.0, "tolerance": 0.2, "fps": 24})
    assert rep["ok"], rep
    bad = quality.run_checks(clip, {"width": 1080, "height": 1920, "duration": 10.0, "tolerance": 0.2, "fps": 24})
    assert not bad["ok"]


def test_envelope_follows_a_synthetic_wav(tmp_path: Path):
    sr = 16000
    x = np.concatenate([np.zeros(sr), (0.5 * np.sin(2 * np.pi * 220 * np.arange(sr) / sr) * 32767).astype(np.int16)]).astype(np.int16)
    p = tmp_path / "s.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr), w.writeframes(x.tobytes())
    env = audio.envelope(p, 24, 48)
    assert max(env[:20]) < 0.2 < max(env[28:])


@pytest.mark.skipif(importlib.util.find_spec("bpy") is None, reason="bpy not installed (pip install bpy==5.2.5 on Python 3.13)")
def test_bpy_renders_one_frame(tmp_path: Path):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from shorts.cinematic3d.blender import core
    sc = bpy.context.scene
    core.setup_render(sc, 128, 224, 24, 2, "CYCLES", 4, False, 2)
    bpy.ops.mesh.primitive_uv_sphere_add()
    bpy.ops.object.light_add(type="SUN")
    bpy.ops.object.camera_add(location=(0, -6, 0), rotation=(1.5708, 0, 0))
    sc.camera = bpy.context.object
    sc.render.filepath = str(tmp_path / "f.png")
    bpy.ops.render.render(write_still=True)
    assert (tmp_path / "f.png").stat().st_size > 500


def test_education_domains_map_to_families():
    assert styles.pick_style("Why the Pythagorean theorem works", "maths", []) == "math"
    assert styles.pick_style("How a bill becomes law", "civics", []) == "society"
    assert styles.pick_style("anything", "Maths Explained", []) == "math"
    assert set(styles.FAMILIES) >= {"math", "society"}


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg missing")
def test_fast_mode_interpolates_12_fps_frames_back_to_24(tmp_path: Path):
    from shorts.cinematic3d import render
    frames = tmp_path / "frames"
    frames.mkdir()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=128x224:rate=12:duration=2", str(frames / "f_%04d.png")], check=True)
    clip = render.frames_to_clip(frames, tmp_path / "c.mp4", 24, (128, 224), step=2, glow=0.2, interpolate=True)
    info = quality.probe(clip)
    assert info["fps"] == 24.0 and abs(info["duration"] - 2.0) < 0.2 and info["frames"] >= 46


def test_sample_spec_has_fast_flag_and_both_topics():
    from shorts.cinematic3d import sample
    assert set(sample.TOPICS) == {"seasons", "pythagoras", "arch"}
    assert "fast" in sample.build_spec.__code__.co_varnames
