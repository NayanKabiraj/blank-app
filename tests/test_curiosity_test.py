import json
from pathlib import Path

from shorts import config, experiments
from shorts.plan import Plan, validate

PLAN = Path(__file__).resolve().parents[1] / "strategy" / "prepared" / "2026-11-28-sun-white-curiosity.json"


def test_curiosity_plan_validates_and_needs_no_intro():
    plan = Plan.model_validate_json(PLAN.read_text(encoding="utf-8"))
    assert plan.format_test == "curiosity"
    # the sample plan still names a (now retired) vox pack: the only problems left are the retired-pack ones, never the curiosity rules
    assert all("RETIRED" in p for p in validate(plan))
    d = json.loads(PLAN.read_text(encoding="utf-8"))
    d["english"]["scenes"][1]["text"] = "In this video you'll see why the Sun looks yellow?"
    assert any("must not be an intro" in p for p in validate(Plan.model_validate(d)))


def test_length_window_switches(monkeypatch):
    monkeypatch.setattr(config, "MIN_DURATION", 40.0)
    monkeypatch.setattr(config, "MAX_DURATION", 59.0)
    config.apply_format_test("")
    assert (config.MIN_DURATION, config.MAX_DURATION) == (40.0, 59.0)
    config.apply_format_test("curiosity")
    assert (config.MIN_DURATION, config.MAX_DURATION) == (25.0, 40.0)


def test_brief_line_names_a_slot(monkeypatch):
    monkeypatch.setattr(experiments, "done", lambda: [])
    import datetime as dt
    assert "slot 1" in experiments.brief_line(dt.date(2026, 12, 1)) and "slot 2" in experiments.brief_line(dt.date(2026, 12, 2))


def test_answer_must_land_before_22_seconds():
    from shorts.plan import answer_time
    plan = Plan.model_validate_json(PLAN.read_text(encoding="utf-8"))
    assert answer_time(plan.english, "english") < 22 and answer_time(plan.hindi, "hindi") < 22
    plan.english.answer_scene = 0
    assert any("set answer_scene" in p for p in validate(plan))
    plan.english.answer_scene = 6            # the sunset scene: too late
    assert any("must land before 22" in p for p in validate(plan))
    plan.english.answer_scene = 1            # the hook cannot be the answer
    assert any("between 2 and" in p for p in validate(plan))


def test_control_shorts_do_not_need_answer_scene():
    plan = Plan.model_validate_json(PLAN.read_text(encoding="utf-8"))
    plan.format_test = ""
    assert not any("answer_scene" in p for p in validate(plan))
