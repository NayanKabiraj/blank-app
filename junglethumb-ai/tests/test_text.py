import numpy as np

from intelligence.story_extractor import extract
from rendering.title_stack import stack
from research import text_research as tr
from settings import at

V = [{"title": f"Man eating leopard {n} killed", "views": 9, "relative": r, "views_per_sub": None, "features": {"text": {"text": "400 KILLS", "words": 2}}} for n, r in ((125, 9.0), (400, 5.0), (30, 4.0), (40, 3.5), (50, 3.1))] + \
    [{"title": "quiet forest birds", "views": 9, "relative": .2, "views_per_sub": None, "features": {}} for _ in range(6)]


class R:
    def json(self):
        return ["q", ["leopard of rudraprayag", "leopard of rudraprayag story"]]


def test_patterns_of_the_videos_that_ran_ahead():
    s = tr.study(V, ["rudraprayag"], lambda *a, **k: R())
    assert s["hooks"]["number"] == {"ahead": 1.0, "others": 0.0} and s["searches"][0] == "leopard of rudraprayag" and "not public" in s["note"]
    assert s["terms"][0][0] in ("leopard", "killed", "man", "eating", "kills")


def test_words_use_only_facts(script):
    s = extract("x", script + "\nIt took 125 people.", "leopard", "Rudraprayag, India")
    w = tr.choose(s, {"searches": ["leopard of rudraprayag"]}, "en")
    assert "125" in w["a"]
    plain = tr.choose(extract("x", script, "leopard", "Rudraprayag"), {"searches": []}, "hi", {"place": "रुद्रप्रयाग"})
    assert "मौत" not in plain["a"] and plain["small"].startswith("रुद्रप्रयाग")
    assert tr.choose(s, {"searches": []}, "en", {"a": "MY WORD"})["a"] == "MY WORD"


def test_stack_fits_and_mixes_scripts(cfg):
    im = stack({"small": "रुद्रप्रयाग का आदमख़ोर", "a": "125 मौतें", "b": "1 तेंदुआ", "tagline": "वह ठीक नीचे था", "english": "LEOPARD OF RUDRAPRAYAG", "chip": "जिम कॉर्बेट | 1925"}, at(cfg["fonts_dir"]), 640, 600)
    assert im.width <= 690 and im.height <= 604 and np.array(im)[..., 3].max() == 255


def test_each_script_gets_its_own_font(cfg):
    from rendering.title_stack import runs
    r = runs("125 मौतें", 100, at(cfg["fonts_dir"]), "num")
    assert [t.strip() for t, _ in r] == ["125", "मौतें"] and "Latin" in r[0][1].path and "Devanagari" in r[1][1].path


def test_band_across_the_top(cfg):
    from rendering.title_stack import band
    im = band({"small": "तल्ला देस की आदमख़ोर", "a": "3 गोलियाँ", "b": "3 बाघ", "tagline": "एक फिर उठकर चल दी", "english": "TALLA DES MAN-EATER"}, at(cfg["fonts_dir"]))
    assert im.width <= 1232 and im.height <= 326 and im.info["big"] > 90
