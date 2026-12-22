"""The VideoExpress job validator and prompt lint (the browser runner is not tested: it needs a signed-in account)."""
import copy
import json
from pathlib import Path

from shorts.videoexpress import plan

EXAMPLE = Path(__file__).resolve().parents[1] / "shorts" / "videoexpress" / "examples" / "two_character_job.json"


def job():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_job_is_valid():
    assert plan.validate(job()) == []


def test_ratio_and_length_are_restricted():
    j = job(); j["ratio"] = "1:1"
    assert any("ratio" in p for p in plan.validate(j))
    j = job(); j["length"] = 25
    assert any("length" in p for p in plan.validate(j))
    j = job(); j["length"] = 610
    assert any("length" in p for p in plan.validate(j))


def test_scene_count_follows_length():
    j = job(); j["length"] = 10
    assert any("needs 1 scene" in p for p in plan.validate(j))


def test_identity_tag_must_be_repeated_word_for_word():
    j = job(); j["scenes"][1]["video_prompt"] = j["scenes"][1]["video_prompt"].replace(j["characters"][0]["tag"], "the monkey")
    assert any("identity tag" in p and "video_prompt" in p for p in plan.validate(j))


def test_prompt_lint_catches_banned_habits():
    base = job()
    for text, needle in (("Camera: slow push-in. ", "labelled fields"), ("masterpiece, 8K. ", "quality boosters"), ("It lasts 10 seconds. ", "duration"), ("At 0:05 he turns. ", "timestamps")):
        j = copy.deepcopy(base); j["scenes"][0]["video_prompt"] = text + j["scenes"][0]["video_prompt"]
        assert any(needle in p for p in plan.validate(j)), text


def test_dialogue_limit_and_transition_are_checked():
    j = job(); j["voice"] = "site"; j["scenes"][0]["video_prompt"] += ' Mo says, "' + " ".join(["word"] * 25) + '"'
    assert any("spoken words" in p for p in plan.validate(j))
    j = job(); j["scenes"][0]["transition"] = "fade"
    assert any("transition" in p for p in plan.validate(j))


def test_music_is_a_mood_or_false():
    j = job(); j["music"] = True
    assert any("music" in p for p in plan.validate(j))
    j["music"] = "calm"
    assert not any("music" in p for p in plan.validate(j))


def test_run_refuses_without_any_way_to_sign_in(monkeypatch, capsys):
    import sys
    from shorts.videoexpress import __main__ as cli
    for k in ("USERVE", "PASSVE", "VIDEOEXPRESS_STORAGE_STATE"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(sys, "argv", ["x", "run", str(EXAMPLE)])
    assert cli.main() == 3
    assert "USERVE" in capsys.readouterr().out


def test_one_minute_needs_six_scenes():
    j = job(); j["length"] = 60
    assert any("6 scene" in p for p in plan.validate(j))


def test_own_voice_narration_is_not_put_in_the_prompt_and_must_fill_the_clip():
    sc = {"video_prompt": "Mo waves.", "narration": "One sunny morning a little monkey waved at the river."}
    assert plan.full_video_prompt(sc).endswith(plan.AMBIENT) and "narrates" not in plan.full_video_prompt(sc)
    assert plan.full_video_prompt(sc, "site").endswith('"One sunny morning a little monkey waved at the river."')
    j = job(); j["scenes"][0]["narration"] = " ".join(["word"] * 30)
    assert any("12-19 words" in p for p in plan.validate(j))
    j = job(); j["scenes"][0]["narration"] = "too short"
    assert any("12-19 words" in p for p in plan.validate(j))


def test_scenes_must_not_look_alike():
    j = job()
    for sc in j["scenes"]:
        sc["image_prompt"] = sc["image_prompt"].replace("a wide shot", "a medium shot", 1)
    types = [plan.shot_type(sc["image_prompt"]) for sc in j["scenes"]]
    j["scenes"] = j["scenes"] * 2 if len(j["scenes"]) < 4 else j["scenes"]
    if len(j["scenes"]) >= 4 and len(set(types)) < 4:
        assert any("look alike" in p for p in plan.validate(j))


def test_image_type_is_optional_and_checked():
    j = job(); j["image_type"] = "claymation"
    assert any("image_type" in p for p in plan.validate(j))
    j["image_type"] = "human"
    assert not any("image_type" in p for p in plan.validate(j))


def test_characters_differ_per_story_and_need_no_reference_image():
    j = job(); j["characters"] = [{"name": "Kaavi", "tag": "Kaavi, the glossy black crow with a white-tipped tail and a bright amber eye"}]
    assert not any("character" in p and "required" in p for p in plan.validate(j))
    j["characters"] = []
    assert any("one to three characters" in p for p in plan.validate(j))
    j["characters"] = [{"name": "A", "tag": "short tag"}]
    assert any("too thin" in p for p in plan.validate(j))


def test_upload_block_is_checked():
    j = job(); j["upload"] = {"title": "x" * 70, "tags": ["a"], "description": ""}
    probs = plan.validate(j)
    assert any("upload.title" in p for p in probs) and any("upload.tags" in p for p in probs) and any("upload.description" in p for p in probs)


def test_story_examples_validate():
    for name in ("story_60s_job.json", "thirsty_crow_60s_job.json"):
        assert plan.validate(plan.load(f"shorts/videoexpress/examples/{name}")) == []


def test_explainer_needs_research_and_main_channel():
    j = job(); j["kind"] = "explainer"
    assert any("research.lesson" in p for p in plan.validate(j)) and any("research.claims" in p for p in plan.validate(j))
    j["research"] = {"lesson": "Halving beats counting.", "claims": [{"text": "2^20 is 1,048,576", "status": "VERIFIED", "sources": ["https://en.wikipedia.org/wiki/Binary_search"]}]}
    j["channel"] = "storybook"
    assert any("main channel" in p for p in plan.validate(j))
    j["channel"] = "main"
    assert not any("research" in p or "main channel" in p for p in plan.validate(j))


def test_runner_module_has_what_run_needs():
    from shorts.videoexpress import runner
    j = plan.load("shorts/videoexpress/examples/story_60s_job.json")
    assert runner.outro_scene(j)["narration"] == plan.CLOSING_LINE
    assert 12 <= plan.words(runner.outro_scene(j)["narration"]) <= 19


def _recipe():
    return plan.load("shorts/videoexpress/examples/masala_omelette_recipe_job.json")["recipe"]


def test_recipe_example_job_and_recipe_validate():
    from shorts.videoexpress import recipe as R
    assert R.validate_recipe(_recipe()) == []
    assert plan.validate(plan.load("shorts/videoexpress/examples/masala_omelette_recipe_job.json")) == []


def test_recipe_validation_catches_accuracy_problems():
    from shorts.videoexpress import recipe as R
    r = _recipe()
    r["steps"][0]["ingredients"] = ["saffron"]
    assert any("not in the ingredient list" in p for p in R.validate_recipe(r))
    r = _recipe(); r["steps"][2].pop("minutes")
    assert any("needs `minutes`" in p for p in R.validate_recipe(r))
    r = _recipe(); r["ingredients"].append({"name": "chicken", "qty": 200, "unit": "g"})
    probs = R.validate_recipe(r)
    assert any("safety" in p for p in probs) and any("no step uses it" in p for p in probs)
    r = _recipe(); r["ingredients"][0]["unit"] = "bucket"
    assert any("unit" in p for p in R.validate_recipe(r))
    r = _recipe(); r["nutrition"] = {"calories": 250}
    assert any("estimate" in p for p in R.validate_recipe(r))


def test_ingredient_scaling_rounds_sensibly():
    from shorts.videoexpress import recipe as R
    two = R.scale_recipe(_recipe(), 2)
    q = {g["name"]: g["qty"] for g in two["ingredients"]}
    assert q["eggs"] == 4 and q["turmeric"] == 0.5 and q["oil"] == 2 and two["servings"] == 2
    three = R.scale_recipe(_recipe(), 3)
    assert {g["name"]: g["qty"] for g in three["ingredients"]}["turmeric"] == 0.75


def test_cook_with_my_ingredients_never_adds_essentials_silently():
    from shorts.videoexpress import recipe as R
    res = R.missing_ingredients(_recipe(), ["eggs", "onion", "salt", "oil"])
    assert "tomato" in res["missing_essential"] and "green chilli" in res["missing_optional"]
    assert res["substitutions"]["green chilli"] == "a pinch of chilli flakes"
    assert "eggs" in res["available"]


def test_recipe_card_and_label_requirement():
    from shorts.videoexpress import recipe as R
    card = R.card_markdown(_recipe())
    assert "2 eggs" in card and "0.25 tsp turmeric" in card and "medium heat, 2 min" in card
    j = plan.load("shorts/videoexpress/examples/masala_omelette_recipe_job.json")
    for sc in j["scenes"]:
        sc.pop("label", None)
    assert any("on-screen labels" in p for p in plan.validate(j))


def test_label_wrapping_keeps_quantities_whole():
    from shorts.videoexpress.runner import wrap_label
    out = wrap_label("2 eggs · 1 onion · 1 tomato\n1 green chilli · 1 tbsp coriander").split("\\N")
    assert all(len(line) <= 26 for line in out) and "1 tomato" in " ".join(out) and not any(line.endswith("· 1") for line in out)


def test_qa_sheet_is_small_and_the_video_is_not_needed_afterwards(tmp_path):
    import shutil, subprocess
    if not shutil.which("ffmpeg"):
        return
    v = tmp_path / "Demo_final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=270x480:rate=12", "-f", "lavfi", "-i", "sine=frequency=300", "-t", "6", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(v)], check=True)
    from shorts.videoexpress import qa
    sheet, report = qa.make(v, tmp_path / "qa")
    assert sheet.exists() and sheet.stat().st_size < 400_000 and "Demo" in report.read_text()


def _doc():
    return plan.load("shorts/videoexpress/examples/moon_tides_documentary_job.json")


def test_documentary_example_validates_and_has_no_characters():
    j = _doc()
    assert plan.validate(j) == [] and j["ratio"] == "16:9" and "characters" not in j


def test_documentary_rules():
    j = _doc(); j["scenes"] = j["scenes"][:8]; j["length"] = 80
    assert any("at least 12 scenes" in p for p in plan.validate(j))
    j = _doc(); j["style"] = "short"
    assert any("needs `style`" in p for p in plan.validate(j))
    j = _doc(); j["scenes"][3]["video_prompt"] = j["scenes"][3]["video_prompt"].replace(j["style"], "")
    assert any("style` sentence must appear" in p for p in plan.validate(j))
    j = _doc(); j["ratio"] = "4:3"
    assert any("16:9 (long form) or vertical 9:16" in p for p in plan.validate(j))
    j = _doc(); j["characters"] = [{"name": "A", "tag": "a character with a long enough tag for the check"}]
    assert any("no characters" in p for p in plan.validate(j))
    j = _doc()
    for sc in j["scenes"]:
        sc.pop("chapter", None)
    assert any("needs chapters" in p for p in plan.validate(j))


def test_documentary_outro_is_a_calm_push_in_without_waving():
    from shorts.videoexpress import runner
    o = runner.outro_scene(_doc())
    assert "wave" not in o["video_prompt"].lower() and _doc()["style"] in o["video_prompt"] and o["narration"] == plan.CLOSING_LINE


def test_drama_example_validates_and_rules():
    import copy, json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/supermoon_mini_drama_job.json").read_text())
    assert plan.validate(j) == []
    a = copy.deepcopy(j); a["scenes"][0]["line"] = "one two three four five six seven eight nine"
    assert any("at most 8" in p for p in plan.validate(a))
    b = copy.deepcopy(j); b["scenes"][2]["seconds"] = 4
    assert any("seconds must be 5" in p for p in plan.validate(b))
    c = copy.deepcopy(j); c["scenes"][1]["video_prompt"] = c["scenes"][1]["video_prompt"].replace("S02 —", "S09 —")
    assert any("shot tag" in p for p in plan.validate(c))
    d = copy.deepcopy(j); d["scenes"][3]["video_prompt"] += " The camera moves slowly."
    assert any("slow word" in p for p in plan.validate(d))
    e = copy.deepcopy(j)
    for sc in e["scenes"]:
        sc.pop("line", None); sc.pop("speaker", None)
    assert any("silent" in p or "seconds must be 4" in p or "quoted" in p for p in plan.validate(e))


def test_jobkit_builds_a_valid_stick_job():
    from shorts.videoexpress import jobkit as K
    chars = [K.character("Sam", "a blue cap"), K.character("Mia", "a red hair bow")]
    shots = [("a wide shot of", "wide shot"), ("a high-angle shot looking down", "high-angle shot"), ("a close-up of", "close-up"), ("a medium shot of", "medium shot")]
    specs = [K.scene(s, sh, "a blank wall calendar", [("Sam", "At the left, {T} points up."), ("Mia", "At the right, {T} tilts her head.")], "One question mark. " + K.NOMARK,
                     "Plain off-white paper fills the rest of the frame.", "{Sam} points.", "{Mia} nods.", "Both cheer.", "pushes in slowly", "Soft pencil scratches.",
                     "Every four years February gets one extra day. Why do we need it? The answer is simple, and it comes from the way Earth moves around the Sun.") for s, sh in shots]
    for k in range(6):
        specs.append(specs[k % 4])
    job = K.stick_job("Kit test", "explainer", "Astronomy", "t", chars, specs, {"title": "t", "description": "d", "tags": ["a", "b", "c", "d", "e"]},
                      {"lesson": "l", "claims": [{"text": "c", "status": "UNVERIFIED", "sources": ["x"]}]})
    assert job["length"] == 100 and job["clips_only"] and job["outro"] is False and job["image_type"] == "2d"
    assert plan.validate(job) == [] or all("look alike" in p for p in plan.validate(job))


def test_clips_only_narration_length_is_for_the_videosly_voice():
    import copy, json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/supermoon_mini_drama_job.json").read_text())
    from shorts.videoexpress import jobkit as K
    chars = [K.character("Sam", "a blue cap"), K.character("Mia", "a red hair bow")]
    shots = [("a wide shot of", "wide shot"), ("a high-angle shot looking down", "high-angle shot"), ("a close-up of", "close-up"), ("a medium shot of", "medium shot")]
    base = "Every four years February gets one extra day. Why do we need it? The answer is simple, and it comes from the way Earth moves around the Sun."
    specs = [K.scene(a, b, "a blank wall calendar", [("Sam", "At the left, {T} points up."), ("Mia", "At the right, {T} tilts her head.")], "One question mark. " + K.NOMARK, "Plain off-white paper fills the rest of the frame.",
                     "{Sam} points.", "{Mia} nods.", "Both cheer.", "pushes in slowly", "Soft pencil scratches.", base) for a, b in shots]
    job = K.stick_job("Lint test", "story", "", "", chars, specs, {"title": "t", "description": "d", "tags": ["a", "b", "c", "d", "e"]})
    assert not any("narration" in p for p in plan.validate(job))
    job["scenes"][0]["narration"] = "Too short for ten seconds of the narrator."
    assert any("narration has" in p for p in plan.validate(job))


def test_ambient_example_validates_and_needs_no_line():
    import json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/rainy_chai_stall_ambient_job.json").read_text())
    assert plan.validate(j) == [] and j["ambient"] is True
    j["scenes"][0]["seconds"] = 3
    assert any("ambient shot" in p for p in plan.validate(j))


def test_cooking_asmr_short_checks_its_recipe():
    import json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/luchi_asmr_short_job.json").read_text())
    assert plan.validate(j) == [] and j["ambient"] is True and j["music"] is False and j["rain"] is False
    assert sum(s["seconds"] for s in j["scenes"]) + 10 <= 60          # a Short of 45-60 s with the closing clip
    j["recipe"]["steps"][3].pop("minutes")
    assert any("recipe:" in p and "minutes" in p for p in plan.validate(j))


def test_recipe_card_with_a_safety_note_but_no_temperature():
    from shorts.videoexpress import recipe as R
    import json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/luchi_asmr_short_job.json").read_text())
    card = R.card_markdown(j["recipe"])
    assert "Safety: Hot oil" in card and "cook to" not in card


def test_job_can_write_its_own_closing_shot_and_keep_clips():
    import json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/luchi_village_short_job.json").read_text())
    assert plan.validate(j) == []
    o = plan.outro_scene(j)
    assert o["video_prompt"].startswith("S10") and o["narration"] == plan.CLOSING_LINE and "veranda" in o["image_prompt"]
    assert sorted(map(int, j["keep_clips"])) == list(range(1, 11))


def test_playlist_step_never_blocks_an_upload(monkeypatch):
    from shorts import playlist, ytauth
    def boom(*a, **k):
        raise RuntimeError("invalid_scope: Bad Request")
    monkeypatch.setattr(ytauth, "credentials", boom)
    r = playlist.add("abc", "VillageCookingStories", "storybook")
    assert "error" in r and "manage" in r["error"]


def test_clips_only_run_records_the_topic_once(tmp_path, monkeypatch):
    from shorts.videoexpress import publish
    monkeypatch.chdir(tmp_path)
    job = {"title": "T 100s", "topic": "A topic", "kind": "explainer", "domain": "D", "characters": [{"name": "Sam"}], "upload": {"title": "A title"}}
    publish._remember(job, "main", {"route": "videosly clips-only"}, "2026-12-11")
    publish._remember(job, "main", {"route": "videosly clips-only"}, "2026-12-11")      # a retried run
    import json
    h = json.loads((tmp_path / "data/videoexpress/history.json").read_text())
    assert len(h) == 1 and h[0]["route"] == "videosly clips-only" and h[0]["title"] == "A title"


def test_contextual_tags_come_from_the_video_and_real_searches(tmp_path):
    import json
    from shorts import contextual as C
    seo = tmp_path / "seo.json"
    seo.write_text(json.dumps({"queries": {"luchi recipe": {"suggest": [
        {"phrase": "luchi chicken recipe", "score": 9}, {"phrase": "luchi recipe bengali style", "score": 8},
        {"phrase": "luchi recipe popi kitchen", "score": 7}, {"phrase": "how to make luchi recipe", "score": 6}]}}}))
    job = {"title": "Dida's Luchi", "upload": {"title": "Dida's Luchi | Village ASMR", "description": "Luchi in a village kitchen."},
           "context": ["bengali luchi", "luchi recipe", "luchi aloo dum", "village cooking", "rainy day cooking"], "series_hashtag": "#bengaliluchi"}
    pk = C.package(job, [str(seo)])
    assert "luchi chicken recipe" not in pk["tags"] and "luchi recipe popi kitchen" not in pk["tags"]      # not in the video / another channel
    assert "luchi recipe bengali style" in pk["tags"] and 5 <= len(pk["tags"]) <= 8
    assert pk["hashtags"][0] == "#bengaliluchi" and all(h.startswith("#") and " " not in h for h in pk["hashtags"])
    assert pk["title"].startswith("Dida's Luchi | Village ASMR #") and pk["description"].endswith(" ".join(pk["hashtags"]))
    assert C.hashtag("hari mirch ko store kaise kare") == "#harimirchstore"


def test_series_jobs_need_contextual_tags():
    import json
    from pathlib import Path
    j = json.loads(Path("shorts/videoexpress/examples/dadi_5_hacks_job.json").read_text())
    assert plan.validate(j) == []
    j["upload"].pop("hashtags")
    assert any("hashtags" in p for p in plan.validate(j))


def test_videometa_sets_a_youtube_scheduled_release(monkeypatch):
    import sys, types
    from shorts import videometa, ytauth
    calls = []
    class Req:
        def __init__(self, r): self.r = r
        def execute(self): return self.r
    class Videos:
        def list(self, **k): return Req({"items": [{"snippet": {"title": "t", "categoryId": "22"}, "status": {"privacyStatus": "public", "containsSyntheticMedia": True, "selfDeclaredMadeForKids": False}}]})
        def update(self, part, body):
            calls.append((part, body))
            return Req({"status": body["status"]} if part == "status" else {"snippet": body["snippet"]})
    class YT:
        def videos(self): return Videos()
    fake = types.ModuleType("googleapiclient.discovery")
    fake.build = lambda *a, **k: YT()
    monkeypatch.setitem(sys.modules, "googleapiclient.discovery", fake)
    monkeypatch.setattr(ytauth, "credentials", lambda *a, **k: None)
    r = videometa.update("storybook", "abc", {"publishAt": "2026-12-12T11:30:00Z"})
    assert r["privacy"] == "private" and r["publishAt"] == "2026-12-12T11:30:00Z"
    part, body = calls[-1]
    assert part == "status" and body["status"]["containsSyntheticMedia"] is True and len(calls) == 1      # snippet untouched, AI label kept


def test_clips_only_short_may_have_four_shots():
    """Rupkothar Rannaghor Shorts (12 Dec 2026): a clips-only drama may be 4-7 quick shots; a full drama still needs 8."""
    import json
    from shorts.videoexpress import plan
    job = json.load(open("jobs/rupkotha/short1_jhal.json"))
    assert not [p for p in plan.validate(job) if "shots (length / 3)" in p]
    job2 = dict(job, clips_only=False)
    assert [p for p in plan.validate(job2) if "8-30 shots" in p]


def test_urlupload_only_takes_videosly_mp4_links_and_full_metadata():
    import pytest
    from shorts import urlupload
    assert urlupload.check_url("https://assets.videosly.ai/videosly/composer/abc/export_1.mp4")
    for bad in ("http://assets.videosly.ai/x.mp4", "https://example.com/x.mp4", "https://assets.videosly.ai/x.webp"):
        with pytest.raises(ValueError):
            urlupload.check_url(bad)
    ok = {"title": "t", "description": "d", "tags": ["a", "b", "c", "d", "e"]}
    assert urlupload.check_meta(ok)
    with pytest.raises(ValueError):
        urlupload.check_meta(dict(ok, tags=["a"]))
    with pytest.raises(ValueError):
        urlupload.check_meta(dict(ok, privacy="unlisted"))


def test_docfilm_job_is_valid_and_has_chapters():
    from shorts import docfilm
    film = docfilm.load("jobs/rupkotha-doc/2026-12-13-biryani-aloo/film.json")
    film = {**film, "tags": film["tags"] or ["a", "b", "c", "d", "e"]}
    assert docfilm.check(film) == []
    ch = docfilm.chapter_lines(film)
    assert ch[0].startswith("0:00 ") and len(ch) >= 3
    assert "অধ্যায়:" in docfilm.description(film)


def test_docfilm_refuses_mismatched_durations_and_foreign_links():
    from shorts import docfilm
    film = docfilm.load("jobs/rupkotha-doc/2026-12-13-biryani-aloo/film.json")
    bad = {**film, "tags": ["a", "b", "c", "d", "e"], "durations": film["durations"][:-1], "narration": ["https://example.com/x.mp4"]}
    problems = " ".join(docfilm.check(bad))
    assert "durations for" in problems and "Videosly mp4" in problems


def test_histdoc_reference_film_is_complete_and_maps_one_to_one(tmp_path):
    import json
    from shorts import histdoc
    doc = histdoc.load("jobs/storysutra-doc/2026-12-14-hampi-vijayanagara/doc.json")
    assert histdoc.check(doc) == []
    files = {p.name for p in histdoc.render(doc, tmp_path)}
    for need in ("01_script.md", "02_image_prompts.json", "03_motion_prompts.json", "04_metadata.md", "05_thumbnails.md",
                 "06_research_sources.md", "07_visual_style_guide.md", "08_character_reference.md", "09_production_checklist.md",
                 "10_asset_manifest.json", "11_qa_report.md", "production_config.json"):
        assert need in files
    imgs = json.loads((tmp_path / "02_image_prompts.json").read_text())
    mots = json.loads((tmp_path / "03_motion_prompts.json").read_text())
    assert [i["scene_id"] for i in imgs] == [m["scene_id"] for m in mots] == [s["id"] for s in doc["scenes"]]
    film = histdoc.film(doc, [10.0] * len(doc["scenes"]), ["https://assets.videosly.ai/x.mp4"])
    assert film["lang"] == "hi" and len(film["beats"]) == len(doc["scenes"]) and film["beats"][0]["chapter"]


def test_histdoc_refuses_untagged_disputed_claims_and_fake_verified():
    import copy
    from shorts import histdoc
    doc = histdoc.load("jobs/storysutra-doc/2026-12-14-hampi-vijayanagara/doc.json")
    bad = copy.deepcopy(doc)
    s = next(x for x in bad["scenes"] if x.get("framing"))
    s.pop("framing")
    bad["claims"][0]["status"] = "VERIFIED"
    bad["claims"][0]["sources"] = bad["claims"][0]["sources"][:1]
    problems = " ".join(histdoc.check(bad))
    assert "needs framing" in problems and "VERIFIED needs two opened sources" in problems


def test_site_voice_names_the_job_language():
    sc = {"video_prompt": "A tigress walks through the forest.", "narration": "चौंसठ लोग, पाँच साल, और एक बाघिन अपने जवान बच्चे के साथ।"}
    assert 'narrates in Hindi, "चौंसठ' in plan.full_video_prompt(sc, "site", "hi")
    assert "narrates in English" in plan.full_video_prompt(sc, "site")
    assert plan.dialogue_words(plan.full_video_prompt(sc, "site", "hi"), "hi") == len(sc["narration"].split())
