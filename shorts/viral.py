"""Daily viral-Shorts research (owner request, 5 Dec 2026): what is getting views on YouTube right now in our families, in English and Hindi, fed into the plans.

    python -m shorts.viral fetch       # search the seeds of strategy/viral-seeds.json, rank the last 7 days' Shorts, write data/viral/latest.json (workflow viral-research.yml, daily 02:25 UTC)
    python -m shorts.viral summary     # the digest the morning brief prints
    python -m shorts.viral plan plan.json   # warnings for a plan: does its research_summary have a `Viral:` line and does the title follow a shape that works

Free and light: yt-dlp reads only the search results page (ids), the official Data API gives the numbers (1 quota unit per 50 videos: about 20 units a day, the quota is
spent on uploads). Public metadata only, nothing downloaded. The search endpoint is unofficial and can fail: then the file says why and the daily run says "NOT AVAILABLE";
never an invented number. The sandbox cannot reach these hosts, the workflow can. vidIQ (MCP, 150 renewable credits a month) is a rare extra, never the backbone.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from . import config

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "strategy" / "viral-seeds.json"
CHANNELS = ROOT / "strategy" / "viral-channels.json"
OUT = config.DATA_DIR / "viral" / "latest.json"
SHORT_MAX = 90            # seconds: Shorts are up to 3 minutes now, but the viral ones we model are short
WINDOW_DAYS = 7
OPENERS_EN = ("why", "how", "what", "do ", "does", "is ", "can ", "this", "the ", "you")


def _hours(published: str, now: dt.datetime) -> float:
    t = dt.datetime.fromisoformat(published.replace("Z", "+00:00"))
    return max(1.0, (now - t).total_seconds() / 3600)


def build_rows(videos: list[dict], channels: dict, now: dt.datetime, lang: str) -> list[dict]:
    """Data API items -> rows for recent Shorts only (pure function, tested)."""
    from .channel_trends import _seconds
    rows = []
    for v in videos:
        sn, stt = v.get("snippet", {}), v.get("statistics", {})
        sec = _seconds(v.get("contentDetails", {}).get("duration", ""))
        pub = sn.get("publishedAt") or ""
        if not pub or not (0 < sec <= SHORT_MAX):
            continue
        h = _hours(pub, now)
        if h > WINDOW_DAYS * 24:
            continue
        views = int(stt.get("viewCount", 0) or 0)
        subs = channels.get(sn.get("channelId"))
        rows.append({"id": v.get("id", ""), "title": sn.get("title", ""), "channel": sn.get("channelTitle", ""), "lang": lang, "views": views, "subs": subs, "seconds": sec,
                     "hours": round(h, 1), "vph": round(views / h, 1), "ratio": round(views / max(subs or 0, 1000), 1), "tags": (sn.get("tags") or [])[:5]})
    return rows


def digest(rows: list[dict]) -> dict:
    """Patterns of the group and the leaders (pure function, tested)."""
    if not rows:
        return {"available": False, "reason": "no recent Shorts returned"}
    out = {"available": True, "videos": len(rows), "langs": {}}
    for lang in sorted({r["lang"] for r in rows}):
        g = [r for r in rows if r["lang"] == lang]
        words = Counter(w for r in g for w in re.findall(r"[\w']{3,}", r["title"].lower()))
        openers = Counter(" ".join(r["title"].lower().split()[:1]) for r in g)
        lead = sorted(g, key=lambda r: -r["vph"])[:8]
        out["langs"][lang] = {
            "videos": len(g), "median_seconds": int(st.median(r["seconds"] for r in g)),
            "share_questions": round(sum(("?" in r["title"]) or bool(re.search(r"(क्यों|कैसे|क्या)", r["title"])) or r["title"].lower().startswith(OPENERS_EN) for r in g) / len(g), 2),
            "median_title_chars": int(st.median(len(r["title"]) for r in g)),
            "top_openers": [w for w, c in openers.most_common(5) if c >= 2],
            "recurring_words": [w for w, c in words.most_common(12) if c >= 3 and w not in ("shorts", "short", "#shorts")][:8],
            "leaders": [{"title": r["title"][:90], "views": r["views"], "vph": r["vph"], "seconds": r["seconds"], "subs": r["subs"], "ratio": r["ratio"], "hours_old": r["hours"]} for r in lead],
            "breakouts": [{"title": r["title"][:90], "views": r["views"], "subs": r["subs"], "ratio": r["ratio"]} for r in sorted(g, key=lambda r: -r["ratio"])[:4] if r["ratio"] >= 10]}
    return out


def channel_leads(yt, watch: dict, now: dt.datetime) -> tuple[list[dict], list[str]]:
    """The newest videos of the watched channels (official API: uploads playlist, 3 quota units per channel): which recent ones are taking off, as topic and packaging signals."""
    from .channel_trends import _seconds
    skip = [w.lower() for w in watch.get("exclude_title_words", [])]
    out, errors = [], []
    for ch in watch.get("channels", []):
        item = None
        for h in ch.get("handles", []):
            try:
                q = {"id": h} if h.startswith("UC") else {"forHandle": h}
                found = yt.channels().list(part="snippet,statistics,contentDetails", **q).execute().get("items", [])
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{ch['name'][:20]} {h}: {str(exc)[:60]}")
                continue
            if found:
                item = found[0]
                break
        if not item:
            errors.append(f"{ch['name'][:30]}: handle not found")
            continue
        try:
            up = item["contentDetails"]["relatedPlaylists"]["uploads"]
            ids = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=30).execute().get("items", [])]
            vids = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute().get("items", []) if ids else []
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{ch['name'][:30]}: {str(exc)[:70]}")
            continue
        rows = []
        for v in vids:
            sn, stt = v["snippet"], v.get("statistics", {})
            h = _hours(sn["publishedAt"], now)
            views = int(stt.get("viewCount", 0) or 0)
            rows.append({"title": sn["title"], "views": views, "hours": round(h, 1), "vph": round(views / h, 1), "seconds": _seconds(v["contentDetails"]["duration"])})
        if not rows:
            continue
        med = max(1, int(st.median(r["views"] for r in rows)))
        recent = [r for r in rows if 6 <= r["hours"] <= 24 * 21 and not any(w in r["title"].lower() for w in skip)]
        lead = sorted(recent, key=lambda r: -r["vph"])[:3]
        out.append({"name": ch["name"], "kind": ch.get("kind", ""), "subs": int(item["statistics"].get("subscriberCount", 0) or 0), "median_views": med,
                    "leaders": [{**r, "x_median": round(r["views"] / med, 1)} for r in lead]})
    return out, errors


def _seed_lang(lang: str) -> list[str]:
    try:
        return json.loads(SEEDS.read_text(encoding="utf-8")).get(lang, [])
    except Exception:  # noqa: BLE001
        return []


def fetch() -> dict:
    """Search the seeds, read the numbers, return {generated, digest, history}. Failures are recorded, not hidden."""
    from . import channel_trends as ct
    from .seo import search_ids
    now = dt.datetime.now(dt.timezone.utc)
    res = {"generated": now.isoformat(timespec="seconds"), "errors": [], "debug": {}}
    try:
        yt = ct._service("youtube", "v3")
    except Exception as exc:  # noqa: BLE001
        return {**res, "digest": {"available": False, "reason": str(exc)[:200]}}
    rows, seen = [], set()
    for lang in ("en", "hi"):
        ids = []
        for q in _seed_lang(lang):
            try:
                got = _search_recent(q)
                res["debug"][q[:30]] = len(got)
                ids += [i for i in got if i not in seen]
            except Exception as exc:  # noqa: BLE001
                res["errors"].append(f"{q[:30]}: {str(exc)[:80]}")
        ids = list(dict.fromkeys(ids))
        seen.update(ids)
        vids = []
        for i in range(0, len(ids), 50):
            vids += yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", [])
        chan_ids = sorted({v["snippet"]["channelId"] for v in vids})
        chans = {}
        for i in range(0, len(chan_ids), 50):
            for c in yt.channels().list(part="statistics", id=",".join(chan_ids[i:i + 50])).execute().get("items", []):
                if not c["statistics"].get("hiddenSubscriberCount"):
                    chans[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
        got_rows = build_rows(vids, chans, now, lang)
        res["debug"][f"{lang}: ids/videos/short+recent"] = [len(ids), len(vids), len(got_rows)]
        rows += got_rows
    res["digest"] = digest(rows)
    try:
        res["channels"], errs = channel_leads(yt, json.loads(CHANNELS.read_text(encoding="utf-8")), now)
        res["errors"] += errs
    except Exception as exc:  # noqa: BLE001
        res["channels"], res["errors"] = [], res["errors"] + [f"channel watch: {str(exc)[:80]}"]
    return res


SP_WEEK_VIEWS_SHORT = "CAMSBAgDGAE%3D"      # YouTube search filter: sort by view count, uploaded this week, under 4 minutes


def _search_recent(query: str, n: int = 25) -> list[str]:
    """The most-viewed videos of the last week (YouTube's own search filter through yt-dlp, results page only: ids). The newest-first search returns brand-new videos with no views,
    so it is only the last fallback after the plain relevance search."""
    from urllib.parse import quote_plus
    from yt_dlp import YoutubeDL
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "ignoreerrors": True, "socket_timeout": 20, "extract_flat": "in_playlist", "playlistend": n}
    urls = [f"https://www.youtube.com/results?search_query={quote_plus(query)}&sp={SP_WEEK_VIEWS_SHORT}", f"ytsearch{n}:{query}", f"ytsearchdate{n}:{query}"]
    with YoutubeDL(opts) as ydl:
        for u in urls:
            try:
                info = ydl.extract_info(u, download=False) or {}
            except Exception:  # noqa: BLE001
                continue
            ids = [e["id"] for e in (info.get("entries") or []) if e and e.get("id") and len(e["id"]) == 11]
            if ids:
                return ids
    return []


def summary(path: Path = OUT, today: dt.date | None = None) -> str:
    """The lines the morning brief prints."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return "Viral Shorts (last 7 days): NOT AVAILABLE (data/viral/latest.json missing: workflow viral-research.yml has not run yet)"
    d = data.get("digest", {})
    if not d.get("available"):
        return f"Viral Shorts (last 7 days): NOT AVAILABLE ({d.get('reason', 'no data')})"
    L = [f"Viral Shorts (last {WINDOW_DAYS} days, {d['videos']} Shorts, data/viral/latest.json from {data.get('generated', '?')[:16]}): copy the SHAPE (title form, length, hook type), never the video:"]
    for lang, g in d["langs"].items():
        L.append(f"  {lang.upper()}: median {g['median_seconds']} s, {int(g['share_questions'] * 100)} % question titles, median title {g['median_title_chars']} chars, openers {', '.join(g['top_openers']) or 'n/a'}, words {', '.join(g['recurring_words'][:6]) or 'n/a'}")
        for r in g["leaders"][:5]:
            L.append(f"    {r['vph']:>7.0f} views/h  {r['views']:>9,} views  {r['seconds']:>2}s  {r['title']}")
        for r in g["breakouts"][:2]:
            L.append(f"    breakout x{r['ratio']}: {r['title']} ({r['subs'] or '?'} subscribers)")
    if data.get("channels"):
        L.append("Watched channels (their newest videos taking off, best 3 per kind; topic and packaging signals only, never copy; `mythology` = research signal only, no video planned from it):")
        kinds = {}
        for c in data["channels"]:
            for r in c["leaders"]:
                kinds.setdefault(c["kind"] or "other", []).append((r["x_median"], c["name"], r))
        for kind, items in kinds.items():
            L.append(f"  {kind}:")
            for xm, name, r in sorted(items, key=lambda t: -t[0])[:3]:
                L.append(f"    x{xm:<5} {r['views']:>9,} views {r['seconds'] // 60:>2}m  {name[:22]}: {r['title'][:80]}")
        gone = [c["name"] for c in data["channels"] if not c["leaders"]]
        if gone:
            L.append("  no recent video: " + ", ".join(n[:22] for n in gone))
    return "\n".join(L)


def plan_problems(plan, today: dt.date | None = None) -> list[str]:
    """Warnings only: a fresh digest exists, so the plan should say which viral pattern it uses (`Viral:` line in research_summary)."""
    try:
        data = json.loads(OUT.read_text(encoding="utf-8"))
        if not data.get("digest", {}).get("available"):
            return []
        gen = dt.datetime.fromisoformat(data["generated"]).date()
    except Exception:  # noqa: BLE001
        return []
    if ((today or dt.date.today()) - gen).days > 3:
        return []
    if "viral:" not in plan.research_summary.lower():
        return ["research_summary should contain a 'Viral:' line: which pattern of today's viral digest (python3 -m shorts.viral summary) this video uses (title shape, hook type, length) and the title shape of the leaders you did NOT copy"]
    return []


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "summary"
    if cmd == "fetch":
        res = fetch()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(summary())
        return 0
    if cmd == "plan" and len(argv) > 1:
        from .plan import Plan
        for p in plan_problems(Plan.model_validate_json(Path(argv[1]).read_text(encoding="utf-8"))):
            print(p)
        return 0
    print(summary())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
