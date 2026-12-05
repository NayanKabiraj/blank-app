"""Mythology policy (5 Dec 2026): plans in the family need the lines, attribution and clean wording; the review gate makes the upload private."""
from types import SimpleNamespace as NS

from shorts import mythology


def _plan(niche="Mythology & Stories", rs="Candidates: x. Mythology: Valmiki Ramayana, book 6. Variants: Kamba Ramayanam differs. Sensitivities: none beyond respectful tone.", en="In the Ramayana, a bridge is built to Lanka.", hi="रामायण के अनुसार लंका तक पुल बना।", prop=None):
    sc = lambda t: NS(text=t, graphic=NS(prop=prop))  # noqa: E731
    return NS(niche=niche, research_summary=rs, english=NS(scenes=[sc(en)], title="The bridge to Lanka", description="A retelling."), hindi=NS(scenes=[sc(hi)], title="लंका का पुल", description="एक कथा।"))


def test_other_niches_are_untouched_and_mythology_is_private():
    p = _plan(niche="Space & Universe")
    assert mythology.plan_problems(p) == [] and mythology.privacy_for(p) is None
    assert mythology.privacy_for(_plan()) == "private"


def test_clean_plan_passes_and_missing_lines_are_flagged():
    assert mythology.plan_problems(_plan()) == []
    bad = mythology.plan_problems(_plan(rs="Candidates: x."))
    assert len(bad) == 3 and all("research_summary" in b for b in bad)


def test_attribution_and_banned_claims():
    assert any("attributes" in p for p in mythology.plan_problems(_plan(en="A bridge is built to Lanka.")))
    assert any("banned" in p for p in mythology.plan_problems(_plan(en="In the Ramayana, science proves the bridge was real.")))
    assert any("banned" in p for p in mythology.plan_problems(_plan(hi="रामायण के अनुसार यह सच में हुआ था।")))
    assert any("deity imagery" in p for p in mythology.plan_problems(_plan(prop="deity")))
