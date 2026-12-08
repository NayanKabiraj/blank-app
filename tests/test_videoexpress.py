"""The VideoExpress job validator and prompt lint (the browser runner is not tested: it needs a signed-in account)."""
import copy
import json
from pathlib import Path

from shorts.videoexpress import plan

EXAMPLE = Path(__file__).resolve().parents[1] / "shorts" / "videoexpress" / "examples" / "two_character_job.json"


def job():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_job_is_valid():
    assert plan.validate(job()) == []


def test_ratio_and_length_are_restricted():
    j = job(); j["ratio"] = "1:1"
    assert any("ratio" in p for p in plan.validate(j))
    j = job(); j["length"] = 25
    assert any("length" in p for p in plan.validate(j))
    j = job(); j["length"] = 70
    assert any("length" in p for p in plan.validate(j))


def test_scene_count_follows_length():
    j = job(); j["length"] = 10
    assert any("needs 1 scene" in p for p in plan.validate(j))


def test_identity_tag_must_be_repeated_word_for_word():
    j = job(); j["scenes"][1]["video_prompt"] = j["scenes"][1]["video_prompt"].replace(j["characters"][0]["tag"], "the monkey")
    assert any("identity tag" in p and "video_prompt" in p for p in plan.validate(j))


def test_prompt_lint_catches_banned_habits():
    base = job()
    for text, needle in (("Camera: slow push-in. ", "labelled fields"), ("masterpiece, 8K. ", "quality boosters"), ("It lasts 10 seconds. ", "duration"), ("At 0:05 he turns. ", "timestamps")):
        j = copy.deepcopy(base); j["scenes"][0]["video_prompt"] = text + j["scenes"][0]["video_prompt"]
        assert any(needle in p for p in plan.validate(j)), text


def test_dialogue_limit_and_transition_are_checked():
    j = job(); j["scenes"][0]["video_prompt"] += ' Mo says, "' + " ".join(["word"] * 25) + '"'
    assert any("spoken words" in p for p in plan.validate(j))
    j = job(); j["scenes"][0]["transition"] = "fade"
    assert any("transition" in p for p in plan.validate(j))


def test_music_is_off_by_default():
    j = job(); j["music"] = True
    assert any("music" in p for p in plan.validate(j))


def test_run_refuses_without_any_way_to_sign_in(monkeypatch, capsys):
    import sys
    from shorts.videoexpress import __main__ as cli
    for k in ("USERVE", "PASSVE", "VIDEOEXPRESS_STORAGE_STATE"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(sys, "argv", ["x", "run", str(EXAMPLE)])
    assert cli.main() == 3
    assert "USERVE" in capsys.readouterr().out


def test_one_minute_needs_six_scenes():
    j = job(); j["length"] = 60
    assert any("6 scene" in p for p in plan.validate(j))


def test_narration_is_added_to_the_video_prompt_and_counted():
    sc = {"video_prompt": "Mo waves.", "narration": "One sunny morning a little monkey waved at the river."}
    assert plan.full_video_prompt(sc).endswith('"One sunny morning a little monkey waved at the river."')
    j = job(); j["scenes"][0]["narration"] = " ".join(["word"] * 30)
    assert any("spoken words" in p for p in plan.validate(j))
    j = job(); j["scenes"][0]["narration"] = "too short"
    assert any("narration is too short" in p for p in plan.validate(j))
