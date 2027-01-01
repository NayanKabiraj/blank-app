import pytest

from intelligence.creative_director import concepts
from intelligence.story_extractor import extract


def test_facts_come_from_the_script(script):
    s = extract("The night leopard", script, "", "Garhwal, India")
    assert s["animal"] == "leopard" and s["question"].startswith("Is it an animal") and s["years"] == ["1925"]
    assert all(e in s["text"] for v in s["evidence"].values() for e in v)


def test_wrong_or_missing_animal_is_refused(script):
    with pytest.raises(ValueError):
        extract("x", script, "crocodile")
    with pytest.raises(ValueError):
        extract("x", "A quiet valley lies in the sun.")


def test_five_different_ideas(script, cfg):
    c = concepts(extract("x", script, "leopard", "Garhwal"), cfg)
    assert len(c) == 5
    for k in ("name", "camera", "light", "prompt", "headline", "what"):
        assert len({x[k] for x in c}) == 5, k
    assert all(1 <= len(x["headline"].split()) <= 5 for x in c)
    assert "behind him" in c[2]["fact"] and "paw prints" in c[4]["fact"]


def test_no_meeting_is_invented(cfg):
    c = concepts(extract("x", "A tiger sleeps by the river. The river is cold. The tiger drinks.", "tiger"), cfg)
    assert c[2]["note"] and "man" not in c[2]["what"].split()


def test_hindi_script_and_headlines(cfg):
    cfg["language"] = "hi"
    c = concepts(extract("x", "तेंदुआ रात को गाँव में आता है। वह उनके पीछे चला था। सुबह पंजों के निशान मिले।", "leopard", "Rudraprayag"), cfg)
    assert any("निशान" in (x["fact"] or "") for x in c) and not any(ch.isascii() and ch.isalpha() for x in c for ch in x["headline"])


def test_own_headline_wins(script, cfg):
    assert concepts(extract("x", script, "leopard"), cfg, {1: "MY WORDS"})[0]["headline"] == "MY WORDS"


def test_headline_follows_the_picture():
    import numpy as np
    from intelligence.variation_manager import fitting

    class C:
        def choose(self, v, w):
            return np.array([.9 if "bridge" in x else .01 if "roof" in x else .09 for x in w])
    c = {"animal": "leopard", "headlines": [("ROOF", "an animal on a roof"), ("BRIDGE", "an animal on a bridge"), ("HUNTER", "a big cat outside")]}
    assert fitting(c, None, C(), set()) == "BRIDGE" and fitting(c, None, C(), {"BRIDGE"}) == "HUNTER"
