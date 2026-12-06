"""All-domain educational engine (6 Dec 2026): catalogue integrity, the daily mix, the research/teaching quality gate (synthetic fixtures, not real research), the ledger and the comment heuristic."""
import copy

from shorts.edu import catalog, check, ledger, planner


def test_catalogue_is_complete_and_consistent():
    assert len(catalog.DOMAINS) == 30 and len(catalog.FORMATS) == 15 and len(catalog.LEVELS) == 4
    assert {"civics", "religion_culture", "medicine", "economics", "law_rights", "food_science"} <= catalog.SENSITIVE
    for f in catalog.FORMATS.values():
        assert f["suits"] == "any" or all(d in catalog.DOMAINS for d in f["suits"])
    for d in catalog.DOMAINS.values():
        assert d["visual"] and len(d["seeds"]) == 3


def test_daily_mix_is_two_two_one_and_diverse():
    s = planner.plan_day("2026-12-07", 5, ledger=[], history=[])
    assert [x["type"] for x in s] == ["trending", "evergreen", "experimental", "trending", "evergreen"]
    assert len({x["domain"] for x in s}) == 5
    assert len({x["format"] for x in s}) == 5
    assert sum(1 for x in s if x["sensitive"]) <= 1
    assert planner.plan_day("2026-12-07", 5, ledger=[], history=[]) == s        # deterministic


def test_no_same_domain_on_consecutive_days_unless_a_trend_or_series_names_it():
    day1 = planner.plan_day("2026-12-07", 5, ledger=[], history=[])
    led = [{"date": "2026-12-07", "domain": x["domain"], "format": x["format"]} for x in day1]
    day2 = planner.plan_day("2026-12-08", 5, ledger=led, history=[])
    assert not ({x["domain"] for x in day1} & {x["domain"] for x in day2})
    hot = day1[0]["domain"]
    day2b = planner.plan_day("2026-12-08", 5, ledger=led, history=[], trend_domains=[hot])
    assert day2b[0]["domain"] == hot and "trend" in day2b[0]["why"]


def test_other_slot_counts_follow_the_same_order():
    assert [x["type"] for x in planner.plan_day("2026-12-09", 3, ledger=[], history=[])] == ["trending", "evergreen", "experimental"]


def _plan():
    src = lambda url, pub, typ: {"url": url, "title": "t", "publisher": pub, "type": typ, "accessed": "2026-12-06", "opened": True}
    return {"topic": "Fixture topic", "english": {"scenes": [{"narration": "A short sentence. Another short one."}]},
            "edu": {"domain": "maths", "format": "simple_complex", "level": "beginner", "learning_objective": "After this the viewer can explain why the squares on the short sides fill the big one.",
                    "research_date": "2026-12-06", "story": {s: i + 1 for i, s in enumerate(catalog.STAGES)},
                    "claims": [{"text": "FIXTURE fact", "kind": "fact", "status": "VERIFIED", "sources": [src("https://example.edu/a", "Univ A", "university"), src("https://example.org/b", "Pub B", "reputable")]}],
                    "visual": {"demonstration": "tiles fly from two squares into the third"}}}


def test_a_complete_plan_passes():
    err, _ = check.check(_plan(), "2026-12-06")
    assert err == []


def test_gate_catches_each_research_failure():
    p = _plan(); p["edu"]["claims"][0]["sources"] = p["edu"]["claims"][0]["sources"][:1]
    assert any("two independent sources" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["claims"][0]["sources"][0]["url"] = "not a url"
    assert any("valid URL" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); del p["edu"]["claims"][0]["sources"][0]["accessed"]
    assert any("accessed" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["claims"][0]["sources"][0]["type"] = "other"; p["edu"]["claims"][0]["sources"][1]["type"] = "other"
    assert any("primary, official" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["claims"].append({"text": "Fusion plants supply the grid", "kind": "prediction", "status": "PARTIALLY VERIFIED", "sources": []})
    assert any("prediction" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["story"].pop("insight")
    assert any("insight" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["visual"] = {}
    assert any("visual" in e for e in check.check(p, "2026-12-06")[0])
    p = _plan(); p["edu"]["learning_objective"] = "Learn stuff"
    assert any("learning_objective" in e for e in check.check(p, "2026-12-06")[0])
    assert any("old" in w for w in check.check(_plan(), "2027-02-01")[1])


def test_difficulty_limits_sentence_length():
    p = _plan(); p["english"]["scenes"][0]["narration"] = " ".join(["word"] * 30) + "."
    assert any("beginner limit" in w for w in check.check(p, "2026-12-06")[1])


def test_sensitive_domains_need_extra_verification_and_are_review_gated():
    p = _plan(); p["edu"]["domain"] = "law_rights"
    err, warn = check.check(p, "2026-12-06")
    assert any("extra_verification" in e for e in err) and any("jurisdiction" in e for e in err)
    p["edu"]["extra_verification"] = {"notes": "checked against the statute text", "jurisdiction": "India"}
    err, warn = check.check(p, "2026-12-06")
    assert err == [] and any("review-gated" in w for w in warn) and check.review_gated(p)
    f = copy.deepcopy(_plan()); f["edu"]["domain"] = "economics"; f["edu"]["extra_verification"] = {"notes": "x"}; f["english"]["scenes"][0]["narration"] = "You should buy this stock."
    assert any("no buy/sell" in e for e in check.check(f, "2026-12-06")[0])
    c = copy.deepcopy(_plan()); c["edu"]["domain"] = "civics"; c["edu"]["extra_verification"] = {"notes": "x"}; c["english"]["scenes"][0]["narration"] = "Vote for the best party."
    assert any("non-partisan" in e for e in check.check(c, "2026-12-06")[0])


def test_ledger_roundtrip_and_comment_heuristic(tmp_path):
    path = tmp_path / "ledger.json"
    e = ledger.record(_plan(), {"en": "abc"}, "2026-12-06", path)
    assert e["accuracy"]["verified"] == 1 and e["sources"]
    assert ledger.attach_metrics("Fixture topic", {"views": 100, "averageViewPercentage": 71.0}, ["Now I understand!", "I'm confused, explain again", "Actually, that is wrong?"], path)
    rep = ledger.report(path)
    assert "Mathematics and Statistics: 1 videos" in rep and "views avg 100" in rep and "viewed% avg 71" in rep and "understood/confused 1/1" in rep
    c = ledger.classify_comments(["Now I understand!", "I'm confused, explain again", "Actually, that is wrong?"])
    assert (c["understood"], c["confused"], c["factual_challenges"]) == (1, 1, 1)
    assert "empty" in ledger.report(tmp_path / "none.json")


def test_verified_needs_opened_sources_and_publish_ready_requires_it():
    p = _plan()
    assert check.publish_ready(p)[0]
    for s in p["edu"]["claims"][0]["sources"]:
        s["opened"] = False
    assert any("actually opened" in e for e in check.check(p, "2026-12-06")[0])
    p["edu"]["claims"][0]["status"] = "PARTIALLY VERIFIED"
    assert check.check(p, "2026-12-06")[0] == []
    ready, why = check.publish_ready(p)
    assert not ready and any("PARTIALLY VERIFIED" in w for w in why)


def test_every_day_has_a_wisdom_slot_and_the_runbrief_shows_the_mix():
    for d in ("2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"):
        slots = planner.plan_day(d, 3, ledger=[], history=[])
        wise = [x for x in slots if x["wisdom"]]
        assert len(wise) == 1 and wise[0]["domain"] in catalog.WISDOM and wise[0]["format"] in catalog.WISDOM_FORMATS
    from shorts import runbrief
    import datetime as dt
    assert "EDUCATION FIRST" in runbrief.brief(dt.datetime(2026, 12, 8, 9, 0, tzinfo=runbrief.IST))


def test_missing_wisdom_line_is_a_warning():
    p = _plan()
    assert any("edu.wisdom" in w for w in check.check(p, "2026-12-06")[1])
    p["edu"]["wisdom"] = "Look for the mechanism before you accept the story, then test it yourself."
    assert not any("edu.wisdom" in w for w in check.check(p, "2026-12-06")[1])
