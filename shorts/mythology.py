"""Mythology policy checks (owner request, 5 Dec 2026; strategy/mythology-policy.md). Applies to a plan whose niche contains "mythology"."""
from __future__ import annotations

import re

REVIEW_FIRST = True        # until the owner lifts it (strategy/mythology-policy.md): mythology videos upload PRIVATE for review
ATTRIBUTION = re.compile(r"(according to|in (the )?[\w' -]{0,30}(ramayana|mahabharata|purana|veda|upanishad|gita)|in some tellings|in the story|tradition|the story goes|legend|"
                         r"के अनुसार|कथा|रामायण|महाभारत|पुराण|वेद|गीता|परंपरा|माना जाता|कहा जाता|कहानी)", re.I)
BANNED = re.compile(r"(science (proves|proved)|scientifically proven|proved by science|literally true|actually happened|never happened|fake story|\blie\b|\bhoax\b|you must (worship|pray|chant)|"
                    r"worship (this|him|her) to|remedy|guaranteed|better than (islam|christianity|hinduism|buddhism|sikhism|jainism)|"
                    r"विज्ञान ने सिद्ध|सच में हुआ था|झूठी कहानी|पूजा करें|उपाय|गारंटी|कभी नहीं हुआ)", re.I)
DEITY_PROPS = {"deity", "god", "idol"}      # there are none in the Paper UI icon set; the check keeps it that way


def is_mythology(plan) -> bool:
    return "mythology" in (getattr(plan, "niche", "") or "").lower()


def privacy_for(plan) -> str | None:
    """'private' while the review gate is on (the upload is never scheduled); None = the channel default."""
    return "private" if REVIEW_FIRST and is_mythology(plan) else None


def plan_problems(plan) -> list[str]:
    if not is_mythology(plan):
        return []
    out = []
    rs = plan.research_summary.lower()
    for marker, what in (("mythology:", "the source texts"), ("variants:", "how the telling differs by region or era"), ("sensitivities:", "what could offend or be misread and how the script avoids it")):
        if marker not in rs:
            out.append(f"mythology policy: research_summary needs a '{marker.title()}' line with {what} (strategy/mythology-policy.md)")
    for lang in ("english", "hindi"):
        s = getattr(plan, lang, None)
        if s is None:
            continue
        scenes = list(s.scenes) if hasattr(s, "scenes") else []
        text = " ".join(sc.text for sc in scenes)
        if not ATTRIBUTION.search(text):
            out.append(f"mythology policy ({lang}): the narration never attributes the story (\"In the Mahabharata ...\", \"according to ...\", \"in some tellings\"): retell, do not assert")
        m = BANNED.search(text + " " + (s.title or "") + " " + (s.description or ""))
        if m:
            out.append(f"mythology policy ({lang}): banned claim or advice wording {m.group(0)!r} (no 'science proves', no literal-history claims, no ritual or remedy advice)")
        for sc in scenes:
            if sc.graphic and (sc.graphic.prop or "") in DEITY_PROPS:
                out.append(f"mythology policy ({lang}): no deity imagery")
    return out
