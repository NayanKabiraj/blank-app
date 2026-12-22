"""Update an uploaded video's title, description, tags and scheduled release (publishAt) (owner request, 11 Dec 2026: contextual hashtags also on videos already published).

    python -m shorts.videometa <channel> <video_id> meta.json        # meta.json: {"title": ..., "description": ..., "tags": [...]} (any of them)

Needs the YouTube "manage" scope (granted by the 11 Dec 2026 sign-in); the category and other snippet fields are kept. Quota: list 1 + update 50 units.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import ytauth

SCOPES = ["https://www.googleapis.com/auth/youtube"]


def update(channel: str, video_id: str, meta: dict) -> dict:
    """meta: any of title, description, tags (the snippet) and publishAt (RFC 3339, e.g. "2026-12-12T11:30:00Z"): with publishAt the video is made
    private with YouTube's own scheduled release, so it sits in YouTube Studio as "Scheduled" and goes public by itself; its AI label and other status settings are kept."""
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=ytauth.credentials("en", SCOPES, channel), cache_discovery=False)
    items = yt.videos().list(part="snippet,status", id=video_id).execute().get("items", [])
    if not items:
        return {"error": f"video {video_id} not found on this channel's credentials"}
    out = {"video_id": video_id}
    if any(meta.get(k) for k in ("title", "description", "tags")):
        sn = items[0]["snippet"]
        body = {"id": video_id, "snippet": {"title": (meta.get("title") or sn["title"])[:100], "description": (meta.get("description") or sn.get("description", ""))[:4900],
                                            "tags": meta.get("tags") or sn.get("tags", []), "categoryId": sn["categoryId"]}}
        for k in ("defaultLanguage", "defaultAudioLanguage"):
            if sn.get(k):
                body["snippet"][k] = sn[k]
        res = yt.videos().update(part="snippet", body=body).execute()
        out.update(title=res["snippet"]["title"], tags=res["snippet"].get("tags", []))
    if meta.get("publishAt"):
        st = dict(items[0]["status"])
        keep = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
        body = {"id": video_id, "status": {**keep, "privacyStatus": "private", "publishAt": meta["publishAt"]}}
        res = yt.videos().update(part="status", body=body).execute()
        out.update(privacy=res["status"].get("privacyStatus"), publishAt=res["status"].get("publishAt"))
    if meta.get("privacy") in ("public", "unlisted", "private"):   # owner, 22 Dec 2026: restore a video the unschedule call made private
        st = dict(items[0]["status"])
        keep = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
        res = yt.videos().update(part="status", body={"id": video_id, "status": {**keep, "privacyStatus": meta["privacy"]}}).execute()
        out.update(privacy=res["status"].get("privacyStatus"), publishAt=res["status"].get("publishAt"))
    if meta.get("unschedule"):       # owner, 22 Dec 2026: keep the video but cancel its scheduled release (stays private, no publishAt)
        st = dict(items[0]["status"])
        keep = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
        res = yt.videos().update(part="status", body={"id": video_id, "status": {**keep, "privacyStatus": "private", "publishAt": None}}).execute()
        out.update(privacy=res["status"].get("privacyStatus"), publishAt=res["status"].get("publishAt"))
    return out


def main() -> int:
    channel, vid, path = sys.argv[1], sys.argv[2], sys.argv[3]
    meta = json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else json.loads(path)
    try:
        print(json.dumps(update(channel, vid, meta), ensure_ascii=False))
        return 0
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"error": str(e)[:300], "reason": ytauth.classify(e)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
