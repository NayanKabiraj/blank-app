import json
from pathlib import Path

from shorts import curiousdoc, docfilm

REF = Path(__file__).resolve().parent.parent / "jobs" / "curiousloop-doc" / "rome-reference" / "script.json"


def test_jobs_are_locked_off_and_split_in_two():
    s = curiousdoc.load(REF)
    j = curiousdoc.jobs(s)
    assert [len(x["scenes"]) for x in j] == [25, 25]                      # 49 lines + the end-screen clip
    assert all("no zoom, no pan" in sc["video_prompt"] for x in j for sc in x["scenes"])
    assert all(x["kind"] == "documentary" and x["channel"] == "main" and x["clips_only"] for x in j)


def test_compose_and_film_line_up():
    s = curiousdoc.load(REF)
    ids = [f"lib:{i}" for i in range(len(s["lines"]))]
    comps = curiousdoc.compose(s, ids)
    assert sum(len(c["segments"]) for c in comps) == len(s["lines"]) and len(comps) == 3
    f = curiousdoc.film(s, [10.0] * len(s["lines"]), [f"https://assets.videosly.ai/{k}.mp4" for k in "abc"])
    assert f["motion"] == "none"
    assert docfilm.check(f) == []


def test_scene_kinds_make_documentary_prompts():
    for kind in ("war", "siege", "map", "artifact"):
        sc = curiousdoc.scene({"kind": kind, "subject": "the Roman Empire"})
        assert len(sc["image_prompt"].split()) >= 120 and len(sc["video_prompt"].split()) >= 90
        assert "no zoom, no pan" in sc["video_prompt"]
    assert "no writing" in curiousdoc.scene({"kind": "map", "subject": "x"})["image_prompt"]
    assert "no blood" in curiousdoc.scene({"kind": "war", "subject": "x"})["image_prompt"]
    notes = curiousdoc.check({"lines": [{"line": "a", "kind": "war", "subject": "x"}]})
    assert any("map scenes" in n for n in notes)
