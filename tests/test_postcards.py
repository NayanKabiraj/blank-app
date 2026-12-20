import json
from pathlib import Path

from PIL import Image


def _hero(tmp_path):
    p = tmp_path / "hero.jpg"
    Image.new("RGB", (1080, 1920), (200, 140, 60)).save(p)
    return str(p)


def test_recipe_card_is_one_wide_page(tmp_path):
    from shorts import postcards
    job = json.loads(Path("jobs/rupkotha/family_beguni_sample.json").read_text(encoding="utf-8"))
    out = postcards.render(postcards.spec_from_job(job, _hero(tmp_path)), tmp_path / "card.jpg")
    im = Image.open(out)
    assert im.width == 1080 and 1300 < im.height < 2600


def test_hack_card_from_job(tmp_path):
    from shorts import postcards
    job = {"short": "hacks", "card": {"title": "t", "ingredients": ["ধনেপাতা গ্লাসে", "ডিম ফুটন্ত জলে"], "steps": ["১. ডাঁটা জল টানে", "২. গরমে খোসা ওঠে"]},
           "upload": {"title": "ডালে নুন বেশি হলে কী করবেন | 5 Kitchen Hacks", "description": "দুটো কৌশল।"}}
    spec = postcards.spec_from_job(job, _hero(tmp_path))
    assert spec["kind"] == "hacks" and spec["hacks"][0] == ["ধনেপাতা গ্লাসে", "ডাঁটা জল টানে"]
    assert Image.open(postcards.render(spec, tmp_path / "h.jpg")).width == 1080
