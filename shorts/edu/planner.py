"""The daily editorial mix: which domains, formats and difficulty levels today's videos use. Deterministic for a date; reads the ledger so the mix rotates.

Slot types (spec F): trending (emerging topics), evergreen (always-useful subjects), experimental (the least-used domain with an unusual format). For 5 videos: 2 trending, 2 evergreen, 1 experimental;
for other counts the order T, E, X, T, E repeats. The mix is a starting rule: `--trend-domains` (from research, e.g. the viral digest) overrides the trending picks, and a domain used yesterday is allowed
again only when it is named there (a compelling trend or a multi-part series)."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

from . import LEDGER, catalog

ORDER = ["trending", "evergreen", "experimental", "trending", "evergreen"]
LEVEL_CYCLE = ["beginner", "enthusiast", "beginner", "intermediate", "enthusiast", "advanced"]
# how the channel's existing niches (shorts/niches.py) map to domains, so earlier videos count in the rotation
NICHE_TO_DOMAIN = {"Space & Universe": "space", "Science Explained": "physics", "Human Body": "biology", "Brain & Psychology": "psychology", "History Explained": "history", "Indian Heritage": "history",
                   "How Tech Works": "tech_ai", "AI Explained": "tech_ai", "Technology": "tech_ai", "Engineering Marvels": "engineering", "How It's Made": "engineering", "Myth Busters": "myths",
                   "Earth & Nature": "wildlife", "What If": "physics", "Mythology & Stories": "religion_culture"}


def _h(s: str) -> int:
    return int(hashlib.sha1(s.encode()).hexdigest()[:8], 16)


def load_ledger(path: Path = LEDGER) -> list[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []


def usage(ledger: list[dict], history: list[dict] | None = None) -> tuple[dict[str, int], dict[str, str], list[str]]:
    """(count per domain, last date per domain, last formats). The channel's earlier history (niche names) counts too."""
    counts: dict[str, int] = {}
    last: dict[str, str] = {}
    formats: list[str] = []
    for e in sorted(ledger, key=lambda e: e.get("date", "")):
        d = e.get("domain")
        counts[d] = counts.get(d, 0) + 1
        last[d] = e.get("date", "")
        if e.get("format"):
            formats.append(e["format"])
    for h in history or []:
        d = NICHE_TO_DOMAIN.get(h.get("niche", ""))
        if d:
            counts[d] = counts.get(d, 0) + 1
            last[d] = max(last.get(d, ""), h.get("date", ""))
    return counts, last, formats


def plan_day(date: str, slots: int = 5, ledger: list[dict] | None = None, history: list[dict] | None = None, trend_domains: list[str] | None = None, series: list[str] | None = None) -> list[dict]:
    ledger = load_ledger() if ledger is None else ledger
    counts, last, past_formats = usage(ledger, history)
    day = dt.date.fromisoformat(date)
    yesterday = (day - dt.timedelta(days=1)).isoformat()
    allowed_repeat = set(trend_domains or []) | set(series or [])
    picked: list[dict] = []
    used_domains: set[str] = set()
    used_formats: set[str] = set()
    sensitive_today = 0
    recent_formats = past_formats[-6:]

    def candidates(kind: str) -> list[str]:
        out = []
        for d in catalog.DOMAINS:
            if d in used_domains:
                continue
            if last.get(d) == yesterday and d not in allowed_repeat:
                continue                                                    # no same category on consecutive days
            if d in catalog.SENSITIVE and sensitive_today >= 1:
                continue                                                    # at most one review-gated domain a day
            out.append(d)
        return out

    def pick_format(d: str, unusual: bool, wise_slot: bool = False) -> str:
        suited = [f for f in catalog.FORMATS.values() if f["suits"] == "any" or d in f["suits"]]
        if d in catalog.WISDOM and wise_slot:
            suited = [f for f in suited if f["id"] in catalog.WISDOM_FORMATS] or suited
        fresh = [f for f in suited if f["id"] not in used_formats and f["id"] not in recent_formats] or [f for f in suited if f["id"] not in used_formats] or suited
        fresh.sort(key=lambda f: (f["suits"] == "any" if unusual else f["suits"] != "any", _h(f"{date}|{d}|{f['id']}")))
        return fresh[0]["id"]

    for i in range(slots):
        kind = ORDER[i % len(ORDER)]
        pool = candidates(kind)
        if not pool:
            pool = [d for d in catalog.DOMAINS if d not in used_domains]
        if kind == "trending":
            hot = [d for d in (trend_domains or []) if d in pool]
            calm = [d for d in pool if d not in catalog.SENSITIVE] or pool       # without a named trend a review-gated domain is not a stand-in
            domain = hot[0] if hot else min(calm, key=lambda d: (counts.get(d, 0), _h(f"{date}|T|{d}")))
            why = "named by the research (trend)" if hot else "NO trend data given: least-covered domain stands in until research names one"
        elif kind == "evergreen":
            if slots >= 3 and not any(x["wisdom"] for x in picked):
                wise = [d for d in pool if d in catalog.WISDOM and d not in catalog.SENSITIVE] or [d for d in pool if d in catalog.WISDOM] or pool
                domain = min(wise, key=lambda d: (counts.get(d, 0), _h(f"{date}|W|{d}")))
                why = "WISDOM slot: how to think, what the past teaches, how to live and work well (the takeaway is a lesson to remember)"
            else:
                domain = min(pool, key=lambda d: (counts.get(d, 0) + (1 if d == "myths" else 0), _h(f"{date}|E|{d}")))
                why = "evergreen: least recently covered always-useful subject"
        else:
            rare = sorted(pool, key=lambda d: (counts.get(d, 0), _h(f"{date}|X|{d}")))
            domain = rare[0]
            why = "experimental: the least-used domain, unusual format"
        is_wise = why.startswith("WISDOM")
        fmt = pick_format(domain, unusual=(kind == "experimental"), wise_slot=is_wise)
        used_domains.add(domain)
        used_formats.add(fmt)
        if domain in catalog.SENSITIVE:
            sensitive_today += 1
        level = LEVEL_CYCLE[(_h(date) + i) % len(LEVEL_CYCLE)] if kind != "experimental" else ("intermediate" if _h(date) % 2 else "advanced")
        dom = catalog.DOMAINS[domain]
        picked.append({"slot": i + 1, "type": kind, "domain": domain, "domain_name": dom["name"], "format": fmt, "format_name": catalog.FORMATS[fmt]["name"], "level": level,
                       "sensitive": domain in catalog.SENSITIVE, "wisdom": is_wise, "visual": dom["visual"], "cinematic_family": dom["family"], "seed_topics": dom["seeds"], "trend_queries": dom["trend_queries"], "why": why})
    return picked


def render(slots: list[dict], date: str) -> str:
    lines = [f"EDUCATIONAL MIX for {date} ({len(slots)} videos)"]
    for s in slots:
        lines.append(f"  {s['slot']}. [{s['type']:<12}] {s['domain_name']}  |  {s['format_name']}  |  {s['level']}" + ("  | REVIEW-GATED (sensitive: extra verification)" if s["sensitive"] else "") + ("  | WISDOM" if s.get("wisdom") else ""))
        lines.append(f"       why: {s['why']}")
        lines.append(f"       visual: {s['visual']}")
        lines.append(f"       seeds (verify first, not final): {'; '.join(s['seed_topics'])}")
    return "\n".join(lines)
