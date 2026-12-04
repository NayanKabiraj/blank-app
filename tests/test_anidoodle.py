"""Chalkboard film format (3 Dec 2026): static film checks, timing helpers, and the plan validator hook. No engine, no network."""
import json
from pathlib import Path

import pytest

from shorts import anidoodle
from shorts.anidoodle import engine


def test_reference_film_passes_the_static_checks():
    assert anidoodle.film_exists("goosebumps_chalk")
    assert anidoodle.film_problems("goosebumps_chalk", "english", 7) == []
    assert anidoodle.film_problems("goosebumps_chalk", "hindi", 7) == []


def test_missing_scene_and_randomness_are_flagged(tmp_path, monkeypatch):
    monkeypatch.setattr(anidoodle, "FILMS", tmp_path)
    d = tmp_path / "bad_film"
    d.mkdir()
    (d / "film.ts").write_text('import timing from "./timing.json";\nexport const film = chalkFilm(timing, (k) => { k.scoped(0, () => { const x = Math.random(); }); });', encoding="utf-8")
    probs = anidoodle.film_problems("bad_film", "hindi", 3)
    text = " ".join(probs)
    assert "scenes [2, 3]" in text and "Math.random" in text and "k.L(" in text


def test_timing_helpers():
    tl, total = engine.estimate_timeline(["one two three four five six", "seven eight"], "en")
    assert tl[0][0] < tl[0][1] <= tl[1][0] and total > tl[-1][1]
    t = engine.make_timing(tl, total, "hi")
    assert t["lang"] == "hi" and t["scenes"][-1]["outro"] is True and not t["scenes"][0]["outro"]
    json.dumps(t, ensure_ascii=False)


def test_engine_staging_rewrites_the_film_for_the_engine(tmp_path, monkeypatch):
    eng = tmp_path / "e"
    (eng / "src" / "canvas-core").mkdir(parents=True)
    (eng / "src" / "hosts").mkdir(parents=True)
    monkeypatch.setattr(engine, "ensure_engine", lambda: eng)
    engine.stage("goosebumps_chalk", {"fps": 30, "total": 5, "lang": "en", "scenes": []})
    src = (eng / "src" / "canvas-core" / "goosebumps_chalk.ts").read_text(encoding="utf-8")
    assert "export const goosebumps_chalk = chalkFilm" in src and './goosebumps_chalk.timing.json' in src and '"./chalklib/chalk"' in src
    assert (eng / "src" / "canvas-core" / "chalklib" / "chalk.ts").exists()
    assert "mountFilm(goosebumps_chalk)" in (eng / "src" / "hosts" / "page-goosebumps_chalk.ts").read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        engine.stage("Bad Id", {})


def test_the_plan_validator_uses_the_film_checks():
    from shorts.plan import Plan, validate
    raw = json.loads(Path("/tmp/d2/p4_goose.json").read_text(encoding="utf-8")) if Path("/tmp/d2/p4_goose.json").exists() else None
    if raw is None:
        pytest.skip("sample plan not available")
    probs = validate(Plan.model_validate(raw))
    assert not [p for p in probs if "animation pack" in p or "film" in p]


def test_hindi_narration_is_checked_for_voice_glitches():
    from types import SimpleNamespace
    from shorts.plan import _hindi_voice_problems
    ok = SimpleNamespace(scenes=[SimpleNamespace(text="आसमान शाम को लाल क्यों दिखता है? यह नासा भी बताता है।")])
    bad = SimpleNamespace(scenes=[SimpleNamespace(text="NASA ने 2003 में कहा (सच) " + "बहुत " * 25)])
    assert _hindi_voice_problems(ok) == []
    text = " ".join(_hindi_voice_problems(bad))
    assert "Latin" in text and "digits" in text and "symbols" in text and "sentence of" in text


def test_films_declare_a_look_and_the_library_is_staged(tmp_path, monkeypatch):
    assert anidoodle.film_look("goosebumps_chalk") == "chalkboard"
    assert anidoodle.film_look("bull_red_chalk") == "chalkboard"
    assert anidoodle.film_problems("bull_red_chalk", "hindi", 7) == []
    monkeypatch.setattr(anidoodle, "FILMS", tmp_path)
    d = tmp_path / "nolook"
    d.mkdir()
    (d / "film.ts").write_text('import timing from "./timing.json";\nexport const film = chalkFilm(timing, (k) => { k.scoped(0, () => {}); });', encoding="utf-8")
    assert any("LOOK" in p for p in anidoodle.film_problems("nolook", "english", 1))
    libs = {p.name for p in (anidoodle.ROOT / "anidoodle" / "chalklib").glob("*.ts")}
    assert {"chalk.ts", "chalkfig.ts"} <= libs and not ({"pixel.ts", "stick.ts", "paint.ts"} & libs)
