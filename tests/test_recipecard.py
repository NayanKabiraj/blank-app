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


def _fast_job():
    n_seg = [0]

    def seg(n, m=()):                                     # every segment has its own clip (owner, 19 Dec 2026: no clip is replayed)
        n_seg[0] += 1
        return {"narration": n, "cuts": [{"clip": n_seg[0], "start": i * 1.5, "end": (i + 1) * 1.5} for i in range(6)], "measure": list(m)}
    return {"format": "fast", "hook": {"text": "গরম ভোগের খিচুড়ি!"}, "card": {"title": "t", "ingredients": ["a"], "steps": ["b"]}, "end_narration": "x",
            "segments": [seg("গরম খিচুড়ি, ঠিক মাপে!"), seg("দুই", [{"text": "১ কাপ ডাল / 1 cup dal"}, {"text": "২ মিনিট / 2 min"}, {"text": "১ চামচ / 1 tbsp"}]), seg("শেষ, কীভাবে হয়?")],
            "durations": [10.0, 12.0, 10.0, 5.0],
            "upload": {"title": "ভোগের খিচুড়ি | Bhoger Khichuri", "description": "রেসিপি #a #b #c"}}


def test_fast_job_passes_and_composes_cuts():
    from shorts import recipecard
    j = _fast_job()
    assert recipecard.check(j) == []
    c = recipecard.compose(j, ["lib:9", "lib:10", "lib:11"])
    assert len(c["segments"]) == 4 and c["segments"][0]["images"][1] == {"media": "lib:9", "start": 1.5, "end": 3, "volume": 0} and c["segments"][-1]["images"] == []


def test_a_replayed_clip_is_refused():
    from shorts import recipecard
    j = _fast_job()
    j["segments"][1]["cuts"] = j["segments"][0]["cuts"]
    assert any("never replay" in x for x in recipecard.check(j))


def test_fast_rules_are_enforced():
    from shorts import recipecard
    j = _fast_job()
    j["durations"] = [30.0, 30.0, 10.0, 6.0]
    j["segments"][1]["measure"] = [{"text": "১ কাপ / 1 cup", "at": 29.0, "dur": 3.0}] * 3
    j["hook"] = {"text": "এক দুই তিন চার পাঁচ ছয়"}
    j["segments"][0]["cuts"] = [{"clip": 1, "start": 0, "end": 6}]
    j["durations"] = [30.0, 50.0, 10.0, 6.0]
    j["segments"][1]["measure"] = [{"text": "১ কাপ / 1 cup", "at": 49.0, "dur": 3.0}] * 3
    j["segments"][2]["narration"] = "শেষ।"
    j["upload"] = {"title": "Khichuri #recipe", "description": "no tags"}
    p = " | ".join(recipecard.check(j))
    for k in ("30-80 s", "3-5 words", "cuts are 1-4 s", "question", "no hashtags", "description must carry", "runs past the end"):
        assert k in p, k


def test_ass_draws_hook_and_centered_measures():
    from shorts import recipecard
    j = _fast_job()
    assert "hook,,0,0,0," not in recipecard.ass(j, 1080, 1920)      # by default the hook is the picture of shorts/hookart.py
    j["hook"]["art"] = False
    a = recipecard.ass(j, 1080, 1920)
    assert "hook,,0,0,0,,{\\fad(0,200)}গরম ভোগের খিচুড়ি!" in a and "measure,,0,0,0," in a and "1 cup dal" in a


def test_fast_first_segment_opens_with_a_promise_not_a_greeting():
    import json
    from shorts import recipecard
    job = json.load(open("jobs/rupkotha/fast_khichuri_example.json"))
    assert not [q for q in recipecard.fast_problems(job) if "first segment" in q]
    job["segments"][0]["narration"] = "আজ আমরা খিচুড়ি বানাব। শেষ পর্যন্ত দেখুন।"
    assert len([q for q in recipecard.fast_problems(job) if "first segment" in q]) == 2
