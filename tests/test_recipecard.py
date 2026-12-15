from shorts import recipecard


def _job():
    return {"scenes": [{"overlay": ["ধাপ ১", "ফুলকপি ৫০০ গ্রাম"]}, {"overlay": ["পরিবেশন"]}],
            "card": {"title": "ডালনা", "ingredients": ["ফুলকপি ৫০০ গ্রাম", "আলু ২টি"], "steps": ["১. ভাজুন", "২. পরিবেশন"]},
            "durations": [5.0, 4.0, 6.0]}


def test_check_ok_and_problems():
    assert recipecard.check(_job()) == []
    bad = _job()
    bad["durations"] = [5.0, 4.0]
    bad["scenes"][1]["overlay"] = []
    p = recipecard.check(bad)
    assert any("durations" in x for x in p) and any("overlay" in x for x in p)


def test_ass_has_stage_boxes_top_left_and_card():
    a = recipecard.ass(_job(), 1088, 1920)
    assert "PlayResX: 1088" in a and "Style: stage," in a
    stage = next(line for line in a.splitlines() if line.startswith("Style: stage,"))
    assert stage.split(",")[18] == "7"                     # alignment 7 = top-left
    assert a.count("Dialogue: 1,") == 2                    # one box per stage
    assert "ফুলকপি ৫০০ গ্রাম  •  আলু ২টি" in a and "০:00:09.10" not in a
    card = [line for line in a.splitlines() if line.startswith("Dialogue: 2,")]
    assert len(card) == 2 and card[0].split(",")[1] == "0:00:09.10"   # the card starts with the last segment


def test_card_has_like_share_subscribe_after_the_recipe():
    a = recipecard.ass(_job(), 1088, 1920)
    cta = [line for line in a.splitlines() if line.startswith("Dialogue: 3,")]
    assert len(cta) == 1
    assert "লাইক" in cta[0] and "শেয়ার" in cta[0] and "সাবস্ক্রাইব" in cta[0]
    assert cta[0].split(",")[1] == "0:00:11.60"            # the card starts at 9.10 s, the ask 2.5 s later


def test_level_sound_brings_a_quiet_video_to_about_minus_14(tmp_path):
    import shutil
    import subprocess
    import pytest
    if not shutil.which("ffmpeg"):
        pytest.skip("no ffmpeg")
    from shorts import urlupload
    src, dst = tmp_path / "q.mp4", tmp_path / "l.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=6", "-f", "lavfi", "-i", "sine=f=300:d=6", "-af", "volume=-30dB", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(src)], check=True)
    urlupload.level_sound(src, dst)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    assert -17 < lufs < -11
