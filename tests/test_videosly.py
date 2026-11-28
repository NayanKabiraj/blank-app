import datetime as dt

from shorts import videosly as vs


def test_request_is_a_prompt_only_with_the_horror_skill():
    r = vs.request("A guard in an empty tower notices the lift stops on a floor with no button", dt.date(2026, 11, 28))
    assert r["skill"] == "horror-story" and r["duration"] == "medium" and r["aspectRatio"] == "9:16" and r["prompt"].startswith("A horror story.")
    assert not {"script", "composition", "content", "title", "description"} & set(r)
    assert r["idempotencyKey"] == vs.request("A guard in an empty tower notices the lift stops on a floor with no button", dt.date(2026, 11, 28))["idempotencyKey"]


def test_topic_rules():
    assert vs.topic_problems("A guard finds blood in the lift", past=[])
    assert vs.topic_problems("A child hears a voice in the cellar of the old house", past=[])
    assert vs.topic_problems("A Google engineer sees a strange login at night in a quiet office", past=[])
    assert vs.topic_problems("short", past=[])
    ok = "A night-shift guard in an empty office tower notices the lift stops on a floor with no button"
    assert not vs.topic_problems(ok, past=[])
    assert vs.topic_problems(ok, past=["A night shift guard in an empty office tower notices the lift stops on a floor that has no button"])


def test_meta_rules_and_post_args():
    meta = {"title": "The Lift Stopped on Floor 13 (A Fictional Story)", "description": "A fictional AI-made horror story: a night guard and a lift that keeps stopping on a floor that does not exist. Listen to the end. #Shorts #HorrorStory #Fiction",
            "tags": ["horror story", "short horror story", "scary story", "creepy story", "lift horror", "fictional story"], "duration_seconds": 58}
    assert vs.meta_problems(meta) == []
    assert vs.meta_problems({**meta, "duration_seconds": 80}) == [] and vs.meta_problems({**meta, "tags": ["a"]}) and vs.meta_problems({**meta, "title": "x" * 70})
    a = vs.post_args(meta, "vid1", "ch1")
    assert a["aiGenerated"] is True and a["privacy"] in ("private", "public", "unlisted") and a["videoId"] == "vid1" and a["title"] == meta["title"]


def test_history_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(vs, "HISTORY", tmp_path / "h.json")
    assert vs.recent_topics() == []
    vs.record({"topic": "t one two three four five six seven", "videoId": "x"})
    assert vs.recent_topics() == ["t one two three four five six seven"] and "t one" in vs.brief_line()


def test_composition_checks_and_generate_args():
    place = " The place: a self-storage yard at night, rows of grey roller doors, one orange lamp, a small glass office."
    cap = "Low wide shot from ground level along a row of grey roller doors, door nine open one hand's width, pale mist on the concrete, one orange lamp high on a pole giving hard light from above." + place
    seg = lambda n: {"narration": n, "images": [cap]}
    comp = {"language": "en", "segments": [seg(" ".join(["word"] * 30)) for _ in range(5)]}
    a = {"composition": comp, "title": "Unit Nine Opens One Hand Wider (Fiction)", "description": "A fictional AI-made horror story. #Shorts", "hashtags": ["horror", "scary", "fiction", "short", "story"]}
    assert vs.composition_problems("horror", a) == []
    g = vs.generate_args("horror", a, dt.date(2026, 11, 28))
    assert g["skill"] == "horror-story" and g["aspectRatio"] == "9:16" and g["voiceId"] and "prompt" not in g
    assert vs.generate_args("mystery", a)["skill"] == "short-mystery" and "visualStyle" in vs.generate_args("mystery", a)["composition"]
    bad = {**a, "composition": {"language": "en", "segments": [{"narration": "blood on the floor", "images": [cap.replace("The place:", "Place:")]}]}}
    assert vs.composition_problems("horror", bad)


def test_hindi_horror_uses_mortimer_via_en_in():
    place = " The place: a self-storage yard at night, rows of grey roller doors, one orange lamp, a small glass office."
    cap = "Low wide shot from ground level along a row of grey roller doors, door nine open one hand's width, pale mist on the concrete, one orange lamp high on a pole giving hard light from above." + place
    comp = {"language": "hi", "segments": [{"narration": " ".join(["शब्द"] * 30), "images": [cap]} for _ in range(5)]}
    a = {"composition": comp, "title": "यूनिट नौ (काल्पनिक)", "description": "काल्पनिक कहानी #Shorts", "hashtags": ["horror", "scary", "fiction", "short", "story"]}
    assert vs.composition_problems("horror", a) == []
    g = vs.generate_args("horror", a)
    assert g["composition"]["language"] == "en-IN" and g["voiceId"] == "eng-mortimer-male"
    assert vs.generate_args("mystery", a)["composition"]["language"] == "hi"
