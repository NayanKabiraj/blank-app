"""Paper UI format (owner choice 5 Dec 2026): spec building from the plan's graphics, plan validation for animation_pack "paperui", the renderer's file set."""
import json
from pathlib import Path

from shorts import outro
from shorts.paperui import PACK, build
from shorts.plan import Plan, validate

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "shorts" / "examples" / "paperui_sample_plan.json"


def _plan() -> Plan:
    return Plan.model_validate_json(SAMPLE.read_text(encoding="utf-8"))


def test_pack_name_and_files_exist():
    assert PACK == "paperui"
    for f in ("scene.html", "render.cjs", "fonts/Inter-Bold.otf", "fonts/Inter-ExtraBold.otf", "fonts/Inter-Black.otf"):
        assert (ROOT / "shorts" / "paperui" / f).exists(), f


def test_sample_plan_validates_clean_apart_from_notes():
    problems = [p for p in validate(_plan()) if "no graphic (a keyword card will be used)" not in p]
    assert problems == []


def test_non_paperui_pack_is_flagged_and_missing_graphics_are_flagged():
    plan = _plan()
    plan.english.animation_pack = ""
    assert any("paperui" in p for p in validate(plan))
    plan = _plan()
    for sc in plan.english.scenes[1:]:
        sc.graphic = None
    assert any("have no `graphic`" in p for p in validate(plan))


def test_make_spec_maps_graphics_hook_and_outro():
    plan = _plan()
    script = outro.with_outro(plan.english, "en")
    timeline = [(i * 5.0, i * 5.0 + 4.5, sc.text) for i, sc in enumerate(script.scenes)]
    spec = build.make_spec(script.scenes, timeline, 52.0, "en", "portrait", 30, None, script.hook_text)
    kinds = [s["kind"] for s in spec["scenes"]]
    assert kinds[0] == "hook" and spec["scenes"][0]["headline"] == script.hook_text
    assert kinds[-1] == "cta" and spec["scenes"][-1]["headline"] == outro.OUTRO_HEADLINE["en"]
    assert {"keyword", "steps", "compare", "stat", "myth"} <= set(kinds)
    assert (spec["width"], spec["height"]) == (1080, 1920)
    land = build.make_spec(script.scenes, timeline, 52.0, "en", "landscape", 24, {1: "Chapter"})
    assert (land["width"], land["height"]) == (1920, 1080) and land["scenes"][1]["chapter"] == "Chapter"


def test_scene_html_knows_every_graphic_kind():
    html = (ROOT / "shorts" / "paperui" / "scene.html").read_text(encoding="utf-8")
    for kind in ("title", "keyword", "stat", "steps", "flow", "build", "cycle", "race", "compare", "bars", "chat", "quiz", "myth", "hook", "cta"):
        assert f"{kind}:" in html.split("const BODY")[1].split("\n")[0], kind


def test_map_and_timeline_graphics_are_validated():
    from shorts.plan import Graphic, Scene, _scene_problems
    ok_map = Scene(text="The wind reaches Kerala.", keyword="Kerala", graphic=Graphic(kind="map", headline="The route", caption="India", items=["Kerala|76.3|10.2", "Delhi|77.2|28.6"], source="IMD"))
    assert _scene_problems(ok_map, "s") == []
    bad_map = Scene(text="x", graphic=Graphic(kind="map", headline="r", caption="", items=["Kerala|200|10"]))
    assert any("map needs" in p for p in _scene_problems(bad_map, "s"))
    ok_tl = Scene(text="x", graphic=Graphic(kind="timeline", headline="t", items=["1 Jun|Kerala", "8 Jul|Whole country", "Late Sep|Retreat"]))
    assert _scene_problems(ok_tl, "s") == []
    bad_tl = Scene(text="x", graphic=Graphic(kind="timeline", headline="t", items=["1 Jun|Kerala", "no pipe"]))
    assert any("timeline needs" in p for p in _scene_problems(bad_tl, "s"))
    long_src = Scene(text="x", graphic=Graphic(kind="title", headline="t", source="s" * 41))
    assert any("source too long" in p for p in _scene_problems(long_src, "s"))


def test_world_map_data_and_source_reach_the_spec():
    import json as _json
    world = _json.loads((ROOT / "shorts" / "paperui" / "world.json").read_text(encoding="utf-8"))
    names = {f["name"] for f in world}
    assert {"India", "Oman"} <= names and (ROOT / "shorts" / "paperui" / "world.json").stat().st_size < 400_000
    from shorts.plan import DocPlan
    plan = DocPlan.model_validate_json((ROOT / "shorts" / "examples" / "paperui_monsoon_documentary_plan.json").read_text(encoding="utf-8"))
    scenes = plan.english.scenes
    tl = [(i, i * 10.0, i * 10.0 + 9.0, sc.text) for i, sc in enumerate(scenes)]
    spec = build.make_spec(scenes, [(a, b, t) for _, a, b, t in tl], 300.0, "en", "landscape", 24)
    kinds = {s["kind"] for s in spec["scenes"]}
    assert {"map", "timeline"} <= kinds and any(s["source"] == "IMD" for s in spec["scenes"])


def test_documentary_pilot_plan_validates_clean():
    from shorts.plan import DocPlan, validate_doc
    plan = DocPlan.model_validate_json((ROOT / "shorts" / "examples" / "paperui_monsoon_documentary_plan.json").read_text(encoding="utf-8"))
    assert validate_doc(plan) == []
