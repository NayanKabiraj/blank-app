"""Research and teaching quality gate for a plan's `edu` block. Returns (errors, warnings); errors block the video, warnings are shown.

    "edu": {"domain": "maths", "format": "simple_complex", "level": "beginner", "learning_objective": "After this the viewer can explain why 3-4-5 is a right triangle ...",
            "research_date": "2026-12-06",
            "wisdom": "One sentence the viewer can carry into life: what this teaches about thinking, people or the world.",
            "story": {"hook": 1, "question": 2, "concept": 3, "demonstration": 4, "insight": 5, "takeaway": 6},        # scene numbers (1-based) or short text per stage
            "claims": [{"text": "...", "kind": "fact", "status": "VERIFIED", "sources": [{"url": "https://...", "title": "...", "publisher": "...", "type": "primary", "accessed": "2026-12-06", "opened": true}]}],
            "visual": {"treatment": "...", "demonstration": "what moves/changes on screen to teach the concept"},
            "extra_verification": {"reviewed_by": "...", "notes": "...", "jurisdiction": "India"}}        # required for sensitive domains
"""
from __future__ import annotations

import datetime as dt
import re

from . import catalog

URL = re.compile(r"^https?://[^\s/]+\.[^\s/]+")
OPINION_LANG = re.compile(r"\b(best|worst|should|must|everyone knows|obviously)\b", re.I)


def _words(text: str) -> list[str]:
    return re.findall(r"[\w'’]+", text)


def check(plan: dict, today: str | None = None) -> tuple[list[str], list[str]]:
    err: list[str] = []
    warn: list[str] = []
    edu = plan.get("edu")
    if not isinstance(edu, dict):
        return (["no `edu` block in the plan (domain, format, level, learning_objective, story, claims, visual)"], [])
    dom = edu.get("domain")
    if dom not in catalog.DOMAINS:
        err.append(f"edu.domain {dom!r} is not one of the {len(catalog.DOMAINS)} domains (python -m shorts.edu domains)")
    if edu.get("format") not in catalog.FORMATS:
        err.append(f"edu.format {edu.get('format')!r} is not a known format (python -m shorts.edu formats)")
    elif dom in catalog.DOMAINS:
        suits = catalog.FORMATS[edu["format"]]["suits"]
        if suits != "any" and dom not in suits:
            warn.append(f"format {edu['format']} is not a usual fit for domain {dom}")
    level = edu.get("level")
    if level not in catalog.LEVELS:
        err.append(f"edu.level must be one of {', '.join(catalog.LEVELS)}")
    obj = (edu.get("learning_objective") or "").strip()
    if len(_words(obj)) < 8:
        err.append("edu.learning_objective: state what the viewer will be able to explain or do (at least 8 words)")
    elif not re.match(r"(?i)^(after (this|watching)|the viewer|you will|viewers?)", obj):
        warn.append("learning_objective reads best as 'After this the viewer can ...'")
    # --- teaching structure (spec D)
    story = edu.get("story") or {}
    missing = [s for s in catalog.STAGES if not story.get(s)]
    if missing:
        err.append(f"edu.story is missing stage(s): {', '.join(missing)} (hook, question, concept, demonstration, insight, takeaway)")
    wis = (edu.get("wisdom") or "").strip()
    if len(_words(wis)) < 6:
        warn.append("edu.wisdom: add the one-sentence lesson the viewer should remember and can use (rule 38: videos bring knowledge AND wisdom)")
    # --- difficulty language (spec E)
    if level in catalog.LEVELS:
        limit = catalog.LEVELS[level]["max_words_per_sentence"]
        scenes = (plan.get("english") or {}).get("scenes") or []
        for i, sc in enumerate(scenes, 1):
            for sent in re.split(r"(?<=[.!?])\s+", (sc.get("narration") or "").strip()):
                if len(_words(sent)) > limit:
                    warn.append(f"scene {i}: a sentence has {len(_words(sent))} words, above the {level} limit of {limit}: {sent[:60]}...")
    # --- research quality (spec C)
    claims = edu.get("claims") or []
    if not claims:
        err.append("edu.claims is empty: list every important claim with its kind, status and sources")
    today_d = dt.date.fromisoformat(today) if today else dt.date.today()
    rd = edu.get("research_date")
    try:
        r_date = dt.date.fromisoformat(rd)
        if (today_d - r_date).days > 30:
            warn.append(f"research_date {rd} is over 30 days old: re-verify before publishing")
    except Exception:  # noqa: BLE001
        err.append("edu.research_date must be an ISO date (YYYY-MM-DD)")
    for i, c in enumerate(claims, 1):
        where = f"claim {i}"
        if c.get("kind") not in catalog.CLAIM_KINDS:
            err.append(f"{where}: kind must be one of {', '.join(catalog.CLAIM_KINDS)} (separate fact, theory, hypothesis, opinion, prediction)")
        if c.get("status") not in catalog.CLAIM_STATUS:
            err.append(f"{where}: status must be one of {', '.join(catalog.CLAIM_STATUS)}")
        srcs = c.get("sources") or []
        for s in srcs:
            if not URL.match(s.get("url", "")):
                err.append(f"{where}: source without a valid URL ({s.get('title') or s})")
            if s.get("type") not in catalog.SOURCE_TYPES:
                err.append(f"{where}: source type must be one of {', '.join(catalog.SOURCE_TYPES)}")
            try:
                dt.date.fromisoformat(s.get("accessed", ""))
            except Exception:  # noqa: BLE001
                err.append(f"{where}: source needs an `accessed` date (YYYY-MM-DD)")
        if c.get("status") == "VERIFIED" and sum(1 for s in srcs if s.get("opened") is True) < min(2, max(1, len(srcs))):
            err.append(f"{where}: VERIFIED needs sources you actually opened (`opened: true`); a search-result excerpt is only PARTIALLY VERIFIED")
        if c.get("status") in ("VERIFIED", "PARTIALLY VERIFIED"):
            if c.get("kind") == "fact" and len(srcs) < 2:
                err.append(f"{where}: a fact needs at least two independent sources (has {len(srcs)})")
            if c.get("kind") in ("fact", "theory") and srcs and not any(s.get("type") in catalog.STRONG_SOURCES for s in srcs):
                err.append(f"{where}: needs at least one primary, official, university or publication source")
            if len({(s.get("publisher") or s.get("url", "")).lower() for s in srcs}) < min(2, len(srcs)):
                warn.append(f"{where}: the sources look like one publisher: use independent ones")
        if c.get("status") in ("UNVERIFIED", "FICTIONAL ASSUMPTION"):
            warn.append(f"{where} is {c['status']}: leave it out of the narration and the picture, or label it on screen")
        if c.get("kind") == "prediction" and not re.search(r"(?i)(predict|expected|may|could|aims|researchers hope|projected|not yet)", c.get("text", "")):
            err.append(f"{where}: a prediction must be worded as one (may, could, is expected to), never as established fact")
        if c.get("kind") == "opinion" and not re.search(r"(?i)(some|many|critics|supporters|argue|view|according to)", c.get("text", "")):
            warn.append(f"{where}: attribute opinions to who holds them")
    if not any(c.get("kind") == "fact" and c.get("status") == "VERIFIED" for c in claims):
        warn.append("no VERIFIED fact among the claims: what does the video rest on?")
    # --- sensitive domains (health, finance, law, politics, religion)
    if dom in catalog.SENSITIVE:
        ev = edu.get("extra_verification") or {}
        if not ev.get("notes"):
            err.append(f"domain {dom} is sensitive: edu.extra_verification.notes must say how the claims were double-checked")
        if dom in ("medicine", "food_science") and not re.search(r"(?i)(not (medical )?advice|general education|talk to|consult)", " ".join(s.get("narration", "") for s in (plan.get("english") or {}).get("scenes", []))):
            warn.append("health/food topic: say once that this is general education, not medical advice")
        if dom in ("economics", "law_rights") and not ev.get("jurisdiction") and dom == "law_rights":
            err.append("law topic: name the jurisdiction in extra_verification.jurisdiction")
        if dom in ("economics",) and re.search(r"(?i)\b(buy|sell|invest in|guaranteed return)\b", " ".join(s.get("narration", "") for s in (plan.get("english") or {}).get("scenes", []))):
            err.append("economics: no buy/sell/invest advice, concepts only")
        if dom == "civics" and re.search(r"(?i)\b(vote for|vote against|best party|worst party|corrupt)\b", " ".join(s.get("narration", "") for s in (plan.get("english") or {}).get("scenes", []))):
            err.append("civics: no party advocacy or verdicts; stay factual and non-partisan")
        warn.append("sensitive domain: the video is review-gated (private) until the owner approves it")
    # --- visual treatment (spec G)
    vis = edu.get("visual") or {}
    if not (vis.get("demonstration") or "").strip():
        err.append("edu.visual.demonstration: say what moves or changes on screen to teach the concept (a concept with no visual treatment is not allowed)")
    return err, warn


def publish_ready(plan: dict) -> tuple[bool, list[str]]:
    """A video may be published only when every fact claim is VERIFIED from opened sources (and `check` has no errors)."""
    err, _ = check(plan)
    why = list(err)
    for i, c in enumerate((plan.get("edu") or {}).get("claims", []), 1):
        if c.get("kind") == "fact" and c.get("status") != "VERIFIED":
            why.append(f"claim {i} is {c.get('status')}: open the sources and verify it, or cut it")
    return (not why), why


def review_gated(plan: dict) -> bool:
    return (plan.get("edu") or {}).get("domain") in catalog.SENSITIVE
