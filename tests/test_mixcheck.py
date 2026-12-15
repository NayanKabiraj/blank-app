from shorts import mixcheck


def seg(vol=0.05, sounds=None):
    return {"narration": "x", "images": [{"media": "lib:1", "volume": vol}], "sounds": sounds if sounds is not None else [{"sound": "fire-crackle", "volume": 0.1}]}


def test_quiet_mix_passes():
    assert mixcheck.problems({"segments": [seg(), seg(0.03, [{"sound": "garden-day", "volume": 0.12}, {"sound": "kitchen-home", "volume": 0.1}])]}) == []


def test_old_levels_are_refused():
    p = mixcheck.problems({"composition": {"segments": [seg(0.6, [{"sound": "fire-crackle", "volume": 0.5}])]}})
    assert any("clip volume" in x for x in p) and any("0.5 is over" in x or "volume 0.5" in x for x in p)


def test_missing_sound_volume_is_loud_and_refused():
    assert mixcheck.problems({"segments": [seg(0.05, [{"sound": "fire-crackle"}])]})


def test_too_many_sounds():
    s = [{"sound": a, "volume": 0.05} for a in ("a", "b", "c")]
    assert any("at most" in x for x in mixcheck.problems({"segments": [seg(0.05, s)]}))
