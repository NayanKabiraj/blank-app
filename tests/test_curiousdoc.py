import json
from pathlib import Path

from shorts import curiousdoc, docfilm

REF = Path(__file__).resolve().parent.parent / "jobs" / "curiousloop-doc" / "rome-reference" / "script.json"


def test_jobs_are_locked_off_and_split_in_two():
    s = curiousdoc.load(REF)
    j = curiousdoc.jobs(s)
    assert [len(x["scenes"]) for x in j] == [25, 25]                      # 49 lines + the end-screen clip
    assert all("no zoom, no pan" in sc["video_prompt"] for x in j for sc in x["scenes"])
    assert all(x["kind"] == "documentary" and x["channel"] == "main" and x["clips_only"] for x in j)


def test_compose_and_film_line_up():
    s = curiousdoc.load(REF)
    ids = [f"lib:{i}" for i in range(len(s["lines"]))]
    comps = curiousdoc.compose(s, ids)
    assert sum(len(c["segments"]) for c in comps) == len(s["lines"]) and len(comps) == 3
    f = curiousdoc.film(s, [10.0] * len(s["lines"]), [f"https://assets.videosly.ai/{k}.mp4" for k in "abc"])
    assert f["motion"] == "none"
    assert docfilm.check(f) == []


def test_scene_kinds_make_documentary_prompts():
    for kind in ("war", "siege", "map", "artifact"):
        sc = curiousdoc.scene({"kind": kind, "subject": "the Roman Empire"})
        assert len(sc["image_prompt"].split()) >= 120 and len(sc["video_prompt"].split()) >= 90
        assert "no zoom, no pan" in sc["video_prompt"]
    assert "no writing" in curiousdoc.scene({"kind": "map", "subject": "x"})["image_prompt"]
    assert "no blood" in curiousdoc.scene({"kind": "war", "subject": "x"})["image_prompt"]
    notes = curiousdoc.check({"lines": [{"line": "a", "kind": "war", "subject": "x"}]})
    assert any("map scenes" in n for n in notes)


def _research(n_sources=8, n_claims=25):
    src = [{"id": f"S{i}", "title": f"t{i}", "publisher": f"p{i % 4}", "url": "u", "opened": True} for i in range(n_sources)]
    claims = [{"id": f"C{i}", "text": "x", "status": "PARTIALLY VERIFIED", "sources": ["S0"]} for i in range(n_claims)]
    return {"sources": src, "claims": claims, "chronology": [{"when": str(i), "what": "w", "claims": ["C0"]} for i in range(12)],
            "uncertainties": [{"question": "q", "views": ["a", "b"]}] * 4, "voices": [{"who": "w", "what": "x", "claim": "C0"}] * 2}


def test_research_depth_check_and_files(tmp_path):
    lines = [{"line": "a", "claims": [f"C{i}"]} for i in range(25)] + [{"line": "hook", "style": True}]
    ok = {"lines": lines, "research": _research()}
    assert curiousdoc.research_problems(ok) == []
    assert any("opened sources" in p for p in curiousdoc.research_problems({"lines": lines, "research": _research(n_sources=3)}))
    assert any("no `claims`" in p for p in curiousdoc.research_problems({"lines": [{"line": "b"}], "research": _research()}))
    assert any("no research block" in p for p in curiousdoc.research_problems({"lines": lines}))
    curiousdoc.research_files(ok, tmp_path)
    assert {p.name for p in (tmp_path / "research").iterdir()} == {"sources.md", "chronology.md", "fact_check.md", "historical_uncertainties.md"}


def test_jungle_series_is_photorealistic_with_one_tiger_identity():
    sc = curiousdoc.scene({"kind": "tiger", "subject": "walking along a stream"}, "jungle")
    assert "Photorealistic" in sc["image_prompt"] and "stickman" not in sc["image_prompt"]
    assert "pale orange coat" in sc["image_prompt"] and "pale orange coat" in sc["video_prompt"]
    assert "pale orange coat" not in curiousdoc.scene({"kind": "forest", "subject": "x"}, "jungle")["image_prompt"]
    assert len(sc["image_prompt"].split()) >= 120 and "no zoom, no pan" in sc["video_prompt"]
    comp = curiousdoc.compose({"series": "jungle", "lines": [{"line": str(i), "sound": "night-crickets"} for i in range(3)]}, ["lib:1", "lib:2", "lib:3"])
    assert comp[0]["segments"][0]["sounds"] == [{"sound": "night-crickets", "volume": 0.06}, {"sound": "low-drone", "volume": 0.03}]   # ambience only, lighter from 26 Dec 2026 (owner)


def test_scene_card_pastes_the_cast_and_the_frame_layout():
    cast = {"A": "A lean man in khaki.", "B": "An old tigress with a scarred muzzle."}
    ln = {"cast": ["A", "B"], "shot": "Over-the-shoulder shot.", "subject": "A stands before B.", "layout": "A left, B right.",
          "light": "golden dusk", "palette": "orange", "motion": "dust floats."}
    sc = curiousdoc.scene(ln, "jungle", cast)
    for part in (sc["image_prompt"], sc["video_prompt"]):
        assert cast["A"] in part and cast["B"] in part
    assert "Layout: A left, B right." in sc["image_prompt"] and "locked off" in sc["video_prompt"]
    assert len(sc["image_prompt"].split()) < 220


def test_card_problems_flag_unknown_cast_and_missing_fields():
    s = {"cast": {"A": "x"}, "lines": [{"cast": ["Z"], "subject": "s"}]}
    out = curiousdoc.card_problems(s)
    assert any("not in the cast bible" in p for p in out) and any("needs" in p for p in out)


def test_jungle_video_prompt_has_no_garbled_template_text():
    assert "the with fine" not in curiousdoc.scene({"kind": "forest", "subject": "x"}, "jungle")["video_prompt"]


def test_simple_hindi_flags_long_sentences_and_formal_words():
    s = {"lines": [{"line": "परंतु " + " ".join(["शब्द"] * 20) + "।", "chapter": "1 · x"}]}
    assert not any("sentence of" in p for p in curiousdoc.simple_hindi_problems(s))     # no sentence cap by default (owner, 23 Dec 2026)
    out = curiousdoc.simple_hindi_problems(s, max_words=14)
    assert any("sentence of" in p for p in out) and any("परंतु" in p for p in out)
    ok = {"lines": [{"line": "बाघ जंगल में था। लोग डरे हुए थे।", "chapter": f"{i} · y"} for i in range(5)]}
    assert curiousdoc.simple_hindi_problems(ok) == []


def test_long_lines_get_extra_clips_so_nothing_freezes():
    s = curiousdoc.load(REF)
    n = len(s["lines"])
    s["lines"][0]["extra"] = [{"subject": "a second view of the same place"}, {"subject": "a third view"}]
    assert len(curiousdoc.flat_scenes(s)) == n + 2
    # one VideoExpress job per at most 16 clips once there are extras; every flat scene belongs to exactly one job
    spans = curiousdoc.parts_of(s)
    assert spans[0][0] == 0 and spans[-1][1] == n + 2 and all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    assert sum(len(j["scenes"]) for j in curiousdoc.jobs(s)) == n + 2 + 1       # + the end clip
    ids = [f"lib:{i}" for i in range(n + 2)]
    comps = curiousdoc.compose(s, ids)
    assert len(comps[0]["segments"][0]["images"]) == 3
    f = curiousdoc.film(s, [12.0] + [10.0] * (n - 1), ["a", "b", "c"])
    assert len(f["beats"]) == n + 2 and f["line_beats"][0] == 3 and f["durations"][:3] == [4.0, 4.0, 4.0]
    assert f["beats"][1]["chapter"] is None and f["beats"][1]["text"] == f["beats"][0]["text"]
    assert abs(sum(f["durations"]) - (12.0 + 10.0 * (n - 1))) < 0.01


def test_freeze_check_flags_a_long_line_with_one_clip():
    s = {"lines": [{"line": " ".join(["शब्द"] * 40)}, {"line": " ".join(["शब्द"] * 40), "extra": [{}, {}]}]}
    out = curiousdoc.freeze_problems(s)
    assert len(out) == 1 and "line 0" in out[0]


def _scene(shot, cast, subject):
    return {"line": "x", "shot": shot, "cast": cast, "subject": subject}


def test_wildlife_rules_v2_wide_nature_and_no_calm_tiger_pairing():
    good = {"rules_v2": True, "lines": [_scene("Wide shot", [], "a valley"), _scene("Aerial shot", [], "a river"), _scene("High-angle shot", ["CORBETT"], "a tiny figure on a ridge"),
                                        _scene("Wide shot", ["TIGER", "CORBETT"], "a tiger crouched in bushes while a tiny hunter walks by, unaware")]}
    assert curiousdoc.wildlife_rules_problems(good) == []
    bad = {"rules_v2": True, "lines": [_scene("Medium shot", ["TIGER", "CORBETT"], "a tiger sitting beside a man, calm"), _scene("Close-up", ["CORBETT"], "his face"),
                                       _scene("Close-up", ["CORBETT"], "his hands"), _scene("Wide shot", ["CORBETT"], "a man")]}
    msgs = " | ".join(curiousdoc.wildlife_rules_problems(bad))
    assert "at least 60%" in msgs and "at most 12%" in msgs and "at most 55%" in msgs and "wide, aerial or high-angle" in msgs and "'sitting'" in msgs


def test_jungle_compose_is_ambience_only():
    s = {"series": "jungle", "lines": [{"line": "x", "sound": "night-crickets"}, {"line": "y", "sound": "forest-morning"}]}
    comp = curiousdoc.compose(s, ["lib:1", "lib:2"])[0]
    assert all([x["sound"] for x in seg["sounds"]] == [seg_s, "low-drone"] for seg, seg_s in zip(comp["segments"], ["night-crickets", "forest-morning"]))
    assert comp["segments"][0]["sounds"][0]["volume"] == 0.06 and comp["segments"][0]["sounds"][1]["volume"] == 0.03
    assert curiousdoc.JUNGLE_LOOK["music"] == {"track": "none"} and curiousdoc.JUNGLE_LOOK["voice"] == "hin-arjun-male"


def _jungle_script(**extra):
    base = {"series": "jungle", "slug": "t", "title": "t", "topic": "t", "lesson": "t", "clip_name": "T_all_part_{p}_clip{n:02d}_final.mp4", "job_title": "T all part {p}",
            "packaging": {"title": "t", "description": "d", "tags": list("abcde"), "title_card": "t"}, "research": {"sources": [], "claims": []}, "claims": [],
            "end": {"channel": "c", "line": "l", "subject": "a valley", "motion": "mist drifts"},
            "lines": [{"line": "सुबह।", "subject": "a valley", "kind": "forest", "shot": "Wide shot", "motion": "mist drifts", "chapter": f"{i} · x"} for i in range(3)]}
    base.update(extra)
    return base


def test_visual_style_switch_photoreal_default_graphic_novel_option():
    s = _jungle_script()
    assert curiousdoc.visual_style(s) == curiousdoc.JUNGLE_STYLE and "Photorealistic" in curiousdoc.visual_style(s)
    g = _jungle_script(visual_style="graphic_novel")
    assert curiousdoc.visual_style(g) == curiousdoc.GRAPHIC_NOVEL_STYLE
    for sc, expect in ((s, "Photorealistic"), (g, "graphic-novel")):
        job = curiousdoc.jobs(sc)[0]
        assert expect in job["style"] and all(expect in x["image_prompt"] and expect in x["video_prompt"] for x in job["scenes"])
    assert "photorealistic" not in json.dumps(curiousdoc.jobs(g)).lower()
    assert any("visual_style" in m for m in curiousdoc.check(_jungle_script(visual_style="comic")))


def test_music_bed_is_the_default_for_the_jungle_series_and_can_be_switched_off(tmp_path):
    s = _jungle_script()
    f = curiousdoc.film(s, [8.0, 8.0, 8.0], ["l1", "l2", "l3"])
    assert f["music"]["file"] == "assets/music/shadow-of-kumaon.mp3" and f["music"]["volume"] == 0.14
    assert (docfilm.REPO / f["music"]["file"]).is_file()
    assert "music" not in curiousdoc.film(_jungle_script(music="none"), [8.0, 8.0, 8.0], ["l1", "l2", "l3"])
    assert any("music" in m for m in curiousdoc.check(_jungle_script(music="jazz")))
    assert any("music file not found" in m for m in docfilm.check({**_film_stub(), "music": {"file": "assets/music/nope.mp3", "volume": 0.14}}))
    assert any("music volume" in m for m in docfilm.check({**_film_stub(), "music": {"file": "assets/music/shadow-of-kumaon.mp3", "volume": 0.9}}))


def _film_stub():
    c = docfilm.CLIP_PREFIX + "x.mp4"
    return {"title": "t", "description": "d", "tags": list("abcde"), "narration": [docfilm.VOICE_PREFIX + "x.mp4"], "durations": [8.0] * 3,
            "beats": [{"clip": c, "text": "t", "chapter": f"c{i}"} for i in range(3)], "title_card": "t", "end": {"clip": c}}
