"""Numbers that follow from public counts. Views are never called click-through rate: nobody outside a channel can see that."""
import datetime as dt
import statistics as st


def age_days(published: str | None, now: dt.datetime | None = None) -> float | None:
    if not published:
        return None
    now = now or dt.datetime.now(dt.timezone.utc)
    s = published.replace("Z", "+00:00")
    t = dt.datetime.fromisoformat(s if "T" in s or len(s) == 10 else f"{s[:4]}-{s[4:6]}-{s[6:8]}")
    return max((now - (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc))).total_seconds() / 86400, .5)


def measure(videos: list[dict], now: dt.datetime | None = None) -> list[dict]:
    """Adds views_per_day, views_per_sub, engagement and relative (views a day against the median of this set). Missing data stays None."""
    for v in videos:
        v["age_days"] = age_days(v.get("published"), now)
        views = v.get("views")
        v["views_per_day"] = round(views / v["age_days"], 2) if views is not None and v["age_days"] else None
        v["views_per_sub"] = round(views / v["subscribers"], 3) if views is not None and v.get("subscribers") else None
        known = [x for x in (v.get("likes"), v.get("comments")) if x is not None]
        v["engagement"] = round(sum(known) / views, 4) if known and views else None
    for key in ("views_per_day", "views"):                   # the public search gives no dates: compare plain views then
        have = [v[key] for v in videos if v.get(key)]
        if len(have) >= max(3, len(videos) // 2):
            m = st.median(have)
            for v in videos:
                v["relative"] = round(v[key] / m, 2) if v.get(key) else None
            break
    else:
        for v in videos:
            v["relative"] = None
    return videos
