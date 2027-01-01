"""Competitor search. Two sources, and no new key or login is ever asked for:

youtube_api  the YouTube access this repository already has (YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN in the environment, used through shorts/ytauth.py). Ids come from the public
             results page, so a run costs about 2 quota units per 50 videos instead of 100 units per search.
public       yt-dlp reading the public results page only: title, channel, views. Dates, likes and channel sizes are then missing and stay empty.
"""
import os
import re
import sys
from pathlib import Path

from settings import ROOT, log

KINDS = ["{a} documentary", "man eating {a} story", "{a} jungle thriller", "{a} attack mystery", "indian wildlife {a}", "forest investigation {a}"]


def queries(title: str, animal: str, location: str = "", n: int = 6) -> list[str]:
    subject = re.sub(r"[^\w\s-]", " ", title).strip()
    out = [subject] + ([f"{location.split(',')[0]} {animal}"] if location else []) + [k.format(a=animal) for k in KINDS]
    seen, res = set(), []
    for q in out:
        q = " ".join(q.split())
        if q and q.lower() not in seen:
            seen.add(q.lower())
            res.append(q)
    return res[:n]


def has_api() -> bool:
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def flat(query: str, n: int) -> list[dict]:
    from yt_dlp import YoutubeDL
    with YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True, "ignoreerrors": True, "extract_flat": "in_playlist", "socket_timeout": 20}) as y:
        r = y.extract_info(f"ytsearch{n}:{query}", download=False) or {}
    return [e for e in r.get("entries") or [] if e and e.get("id")]


def from_flat(e: dict, query: str) -> dict:
    return {"video_id": e["id"], "title": e.get("title") or "", "channel": e.get("channel") or e.get("uploader") or "", "url": f"https://www.youtube.com/watch?v={e['id']}",
            "thumbnail_url": f"https://i.ytimg.com/vi/{e['id']}/hqdefault.jpg", "views": e.get("view_count"), "likes": None, "comments": None,
            "published": e.get("upload_date"), "subscribers": e.get("channel_follower_count"), "query": query, "source": "public"}


def num(x):
    return int(x) if x is not None else None


def from_api(v: dict, subs: dict, query: str) -> dict:
    sn, s = v.get("snippet", {}), v.get("statistics", {})
    t = sn.get("thumbnails", {})
    best = t.get("maxres") or t.get("standard") or t.get("high") or {}
    return {"video_id": v["id"], "title": sn.get("title", ""), "channel": sn.get("channelTitle", ""), "url": f"https://www.youtube.com/watch?v={v['id']}",
            "thumbnail_url": best.get("url") or f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", "views": num(s.get("viewCount")), "likes": num(s.get("likeCount")),
            "comments": num(s.get("commentCount")), "published": sn.get("publishedAt"), "subscribers": subs.get(sn.get("channelId")), "query": query, "source": "youtube_api"}


def service():
    """The repository's own, already authorized YouTube client."""
    sys.path.insert(0, str(ROOT.parent))
    from googleapiclient.discovery import build
    from shorts import ytauth
    return build("youtube", "v3", credentials=ytauth.credentials(), cache_discovery=False)


def search(title: str, animal: str, location: str, cfg: dict, db=None, find=flat, api=None) -> tuple[list[dict], dict]:
    """(videos, note about the source). Never raises for a missing network or credentials: the note says what happened."""
    lg, r = log(), cfg["research"]
    want = r["provider"]
    use_api = want == "youtube_api" or (want == "auto" and (api is not None or has_api()))
    qs, got, errors = queries(title, animal, location, r["max_queries"]), {}, []
    for q in qs:
        key = f"search:{q}:{r['videos_per_query']}"
        hits = db.cached(key, r["cache_hours"]) if db else None
        if hits is None:
            try:
                hits = [from_flat(e, q) for e in find(q, r["videos_per_query"])]
                if db and hits:
                    db.cache(key, hits)
            except Exception as e:
                errors.append(f"{q}: {type(e).__name__}: {str(e)[:120]}")
                hits = []
        for h in hits:
            got.setdefault(h["video_id"], h)
    vids, source = list(got.values()), "public"
    if use_api and vids:
        try:
            yt = api or service()
            ids, items = [v["video_id"] for v in vids][:150], []
            for i in range(0, len(ids), 50):
                items += yt.videos().list(part="snippet,statistics", id=",".join(ids[i:i + 50])).execute().get("items", [])
            ch, subs = sorted({v["snippet"]["channelId"] for v in items}), {}
            for i in range(0, len(ch), 50):
                for c in yt.channels().list(part="statistics", id=",".join(ch[i:i + 50])).execute().get("items", []):
                    if not c["statistics"].get("hiddenSubscriberCount"):
                        subs[c["id"]] = num(c["statistics"].get("subscriberCount"))
            vids, source = [from_api(v, subs, got[v["id"]]["query"]) for v in items], "youtube_api"
        except Exception as e:
            errors.append(f"YouTube API: {type(e).__name__}: {str(e)[:160]}")
            lg.warning("the YouTube API did not answer, the public numbers are used: %s", errors[-1])
    words = {w for w in re.findall(r"\w+", f"{animal} {title}".lower()) if len(w) > 3}
    vids = [v for v in vids if words & set(re.findall(r"\w+", v["title"].lower()))] or vids      # a result without one word of the subject is not a competitor
    vids.sort(key=lambda v: -(v["views"] or 0))
    return vids[:r["max_videos"]], {"source": source if vids else "none", "queries": qs, "found": len(vids), "errors": errors}
