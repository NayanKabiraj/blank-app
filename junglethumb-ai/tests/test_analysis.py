import cv2
import numpy as np

from analysis.animal_detection import look
from analysis.color_analysis import bars, colours
from analysis.composition_analysis import composition, grid, layout_like
from analysis.scoring import score, text_contrast
from intelligence.creative_director import concepts
from intelligence.story_extractor import extract
from pipeline import dry_tools


def test_colours(scene):
    c = colours(scene)
    assert len(c["dominant"]) == 4 and c["brightness"] < .4 and c["width"] == 1280


def test_black_bars_are_cut():
    im = np.full((360, 480, 3), 120, np.uint8)
    im[:45] = im[-45:] = 0
    assert bars(im).shape[0] == 270


def test_focal_point_and_layout(scene):
    c = composition(scene)
    assert c["focal"][0] > .5
    assert layout_like(grid(scene), grid(scene)) > .99 and layout_like(grid(scene), grid(scene[:, ::-1])) < .3


def test_text_contrast():
    im = np.zeros((100, 200, 3), np.uint8)
    im[30:70, 20:180] = 255
    low = np.full((100, 200, 3), 120, np.uint8)
    assert text_contrast(im, [0, 0, 1, 1]) > 15 and text_contrast(low, [0, 0, 1, 1]) < 1.1


def test_score_has_all_parts_and_finds_faults(scene, cfg, script):
    t = dry_tools()
    c = concepts(extract("x", script, "leopard"), cfg)[4]                # traces only, but the stand-in detector always sees an animal
    s = look(scene, t.det, t.clip, "leopard")
    r = score(scene, scene, c, s, {"box": s["main"]["box"], "text_box": [0, 0, .4, .3], "text_covers_subject": 0}, t.clip, cfg, scene.shape[:2])
    assert set(r["parts"]) == {k for k in cfg["scoring"] if k != "pass_score"}
    assert all(0 <= v <= cfg["scoring"][k] for k, v in r["parts"].items()) and abs(r["total"] - sum(r["parts"].values())) < .11
    assert any("traces" in p for p in r["problems"])


def test_weights_must_add_up(tmp_path):
    import pytest
    import settings
    f = tmp_path / "c.yaml"
    f.write_text((settings.ROOT / "config.yaml").read_text().replace("composition: 15", "composition: 25"))
    with pytest.raises(ValueError):
        settings.load(f)
