import json
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pytest

import main
import pipeline
from intelligence import variation_manager as vm
from intelligence.creative_director import concepts
from intelligence.story_extractor import extract
from rendering.export import save
from rendering.thumbnail_composer import compose
from rendering.typography import CLOCK, block
from settings import at


def test_dry_run_makes_everything(cfg, db, script):
    r = pipeline.run("The night leopard", script, cfg, "leopard", "Garhwal", dry=True, db=db)
    d = Path(r["folder"])
    assert r["status"] == "done" and r["backend"] == "dry-run" and len(r["thumbnails"]) == 5
    for t in r["thumbnails"]:
        im = cv2.imread(t["path"])
        assert im.shape == (720, 1280, 3) and t["total"] > 0 and "not a generated picture" in t["source"]
    page = (d / "report.html").read_text()
    assert "test cards, not generated pictures" in page and page.count("of 100</b>") == 5
    assert len([n for n in zipfile.ZipFile(d / "thumbnails.zip").namelist() if n.endswith(".jpg")]) == 5
    assert json.loads((d / "result.json").read_text())["thumbnails"][0]["rank"] == 1
    assert db.project(r["id"])["status"] == "done" and len(db.rows("SELECT * FROM thumbnails WHERE rank IS NOT NULL")) == 5


class Broken:
    name = "broken"

    def make(self, c, k, seed, avoid):
        if c["concept"] == 2:
            raise RuntimeError("the model crashed")
        from generation.image_generator import DryRun
        return DryRun().make(c, k, seed, avoid)


def test_one_failure_does_not_stop_the_others(cfg, db, script, tmp_path):
    cons = concepts(extract("x", script, "leopard"), cfg)
    done, errors = vm.run(1, cons, Broken(), pipeline.dry_tools(), cfg, tmp_path, db, "leopard")
    assert len(done) == 4 and any("no picture after 4 tries" in e for e in errors)
    assert len(db.rows("SELECT * FROM thumbnails WHERE concept=2 AND state='error'")) == 1 + cfg["max_retries"]
    assert len(db.rows("SELECT * FROM thumbnails WHERE concept=1")) == 1                   # a good one is not made again


def test_failed_project_is_recorded(cfg, db):
    with pytest.raises(ValueError):
        pipeline.run("x", "Nothing here.", cfg, "leopard", dry=True, db=db)
    assert db.rows("SELECT status FROM projects")[0]["status"] == "failed"


@pytest.mark.parametrize("lang,text", [("en", "HE WAS FOLLOWED"), ("hi", "वह पीछे था")])
def test_letters_avoid_the_animal_and_the_clock(scene, cfg, script, lang, text):
    c = concepts(extract("x", script, "leopard"), cfg)[1] | {"headline": text}
    seen = {"main": {"box": [.59, .28, .83, .78]}, "boxes": [], "animals": 1}
    out, pic, made = compose(scene, c, seen, at(cfg["fonts_dir"]), lang, set())
    b = made["text_box"]
    assert out.shape == (720, 1280, 3) and made["text_covers_subject"] < .1 and np.abs(out.astype(int) - pic).max() > 100
    assert not (b[2] * 1280 > CLOCK[0] and b[3] * 720 > CLOCK[1])


def test_hindi_with_digits_is_refused(cfg):
    with pytest.raises(ValueError):
        block("500 लोग", "hi", at(cfg["fonts_dir"]), "white", 600, 300)


def test_export_stays_under_two_megabytes(tmp_path):
    f = save(np.random.default_rng(1).integers(0, 255, (1400, 2500, 3), np.uint8).astype(np.uint8), tmp_path / "a.jpg")
    assert f.stat().st_size < 2_500_000


def test_command_line(tmp_path, script, capsys):
    f = tmp_path / "s.md"
    f.write_text(script, encoding="utf-8")
    y = tmp_path / "c.yaml"
    y.write_text((main.settings.ROOT / "config.yaml").read_text().replace("output_dir: output", f"output_dir: {tmp_path / 'o'}").replace("data/junglethumb.sqlite", str(tmp_path / "x.sqlite")))
    assert main.main(["--title", "T", "--script", str(f), "--animal", "leopard", "--config", str(y), "--dry-run"]) == 0
    assert "5 thumbnails" in capsys.readouterr().out
    assert main.main(["--title", "T", "--script", str(f), "--animal", "whale", "--config", str(y), "--dry-run"]) == 1


def test_stack_leaves_the_face_free(scene, cfg, script):
    c = concepts(extract("x", script, "leopard"), cfg)[0] | {"words": {"small": "THE", "a": "LEOPARD", "b": "1925", "english": "", "chip": ""}}
    for box in ([.35, .2, .75, .95], [.05, .2, .45, .95]):
        seen = {"main": {"box": box}, "boxes": [], "animals": 1}
        out, pic, made = compose(scene, c, seen, at(cfg["fonts_dir"]), "en", set())
        assert out.shape == (720, 1280, 3) and made["text_covers_subject"] < .5 and made["letter"] > .1
