"""data/edu/ledger.json: one record per video, so rotation, quality and learning can be measured. Performance fields are filled only from data the APIs returned; never estimated."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from . import LEDGER, catalog

UNDERSTOOD = re.compile(r"(?i)\b(now i (get|understand)|finally (understand|get)|makes sense|clear(ly)? explained|great explanation|so that's why|i learned|learned something|never knew|nicely explained|thank you for explaining|समझ आ गया|अब समझ|बहुत अच्छे से समझाया|साफ़ समझ)")
CONFUSED = re.compile(r"(?i)\b(confus|don't (get|understand)|did not understand|didn't understand|what\?|lost me|too fast|unclear|doesn't make sense|can you explain|explain (more|again|slower)|समझ नहीं|समझ में नहीं|कन्फ्यूज|फिर से समझाओ|थोड़ा धीरे)")
WRONG = re.compile(r"(?i)\b(wrong|incorrect|actually,|not true|source\??|citation needed|misleading|गलत)")


def classify_comments(comments: list[str]) -> dict:
    """Keyword heuristic, labelled as such: counts of comments signalling understanding, confusion and a factual challenge. Not a substitute for reading them."""
    u = c = w = 0
    flagged: list[str] = []
    for t in comments:
        if CONFUSED.search(t):
            c += 1
        if UNDERSTOOD.search(t):
            u += 1
        if WRONG.search(t):
            w += 1
            flagged.append(t[:140])
    n = len(comments)
    return {"n": n, "understood": u, "confused": c, "factual_challenges": w, "challenge_samples": flagged[:5], "method": "keyword heuristic, read the flagged comments before acting"}


def load(path: Path = LEDGER) -> list[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []


def record(plan: dict, video_ids: dict | None = None, date: str | None = None, path: Path = LEDGER) -> dict:
    edu = plan["edu"]
    claims = edu.get("claims", [])
    entry = {
        "date": date or dt.date.today().isoformat(), "topic": plan.get("topic"), "domain": edu["domain"], "format": edu["format"], "level": edu["level"],
        "learning_objective": edu["learning_objective"], "research_date": edu.get("research_date"),
        "sources": sorted({s["url"] for c in claims for s in c.get("sources", [])}),
        "accuracy": {"claims": len(claims), "verified": sum(1 for c in claims if c.get("status") == "VERIFIED"), "partial": sum(1 for c in claims if c.get("status") == "PARTIALLY VERIFIED"),
                     "unverified": sum(1 for c in claims if c.get("status") in ("UNVERIFIED", "FICTIONAL ASSUMPTION"))},
        "sensitive": edu["domain"] in catalog.SENSITIVE, "video_ids": video_ids or {}, "metrics": {}, "comments": {},
    }
    led = load(path)
    led = [e for e in led if not (e.get("date") == entry["date"] and e.get("topic") == entry["topic"])] + [entry]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(led, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


def attach_metrics(topic: str, metrics: dict, comments: list[str] | None = None, path: Path = LEDGER) -> bool:
    """metrics: only keys the Analytics API returned (views, averageViewPercentage, engagedViews, likes, comments ...)."""
    led = load(path)
    for e in led:
        if e.get("topic") == topic:
            e["metrics"] = metrics
            if comments is not None:
                e["comments"] = classify_comments(comments)
            path.write_text(json.dumps(led, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            return True
    return False


def report(path: Path = LEDGER) -> str:
    led = load(path)
    if not led:
        return "EDU LEDGER: empty (no video has been recorded yet; run `python -m shorts.edu record plan.json` after each build)."
    by: dict[str, list[dict]] = {}
    for e in led:
        by.setdefault(e["domain"], []).append(e)
    lines = [f"EDU LEDGER: {len(led)} videos across {len(by)} of {len(catalog.DOMAINS)} domains"]
    for d, es in sorted(by.items(), key=lambda kv: -len(kv[1])):
        views = [e["metrics"].get("views") for e in es if e.get("metrics", {}).get("views") is not None]
        avp = [e["metrics"].get("averageViewPercentage") for e in es if e.get("metrics", {}).get("averageViewPercentage") is not None]
        conf = sum(e.get("comments", {}).get("confused", 0) for e in es)
        und = sum(e.get("comments", {}).get("understood", 0) for e in es)
        lines.append(f"  {catalog.DOMAINS[d]['name']}: {len(es)} videos, levels {sorted({e['level'] for e in es})}, "
                     f"views {('avg %.0f' % (sum(views) / len(views))) if views else 'NOT AVAILABLE'}, viewed% {('avg %.0f' % (sum(avp) / len(avp))) if avp else 'NOT AVAILABLE'}, comments understood/confused {und}/{conf}")
    unused = [catalog.DOMAINS[d]["name"] for d in catalog.DOMAINS if d not in by]
    lines.append(f"  not yet covered ({len(unused)}): " + ", ".join(unused))
    lines.append("  Samples are small: one video never decides a domain's fate (strategy/learnings.md).")
    return "\n".join(lines)
