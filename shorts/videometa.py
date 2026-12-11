"""Update an uploaded video's title, description and tags (owner request, 11 Dec 2026: contextual hashtags also on videos already published).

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
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=ytauth.credentials("en", SCOPES, channel), cache_discovery=False)
    items = yt.videos().list(part="snippet", id=video_id).execute().get("items", [])
    if not items:
        return {"error": f"video {video_id} not found on this channel's credentials"}
    sn = items[0]["snippet"]
    body = {"id": video_id, "snippet": {"title": (meta.get("title") or sn["title"])[:100], "description": (meta.get("description") or sn.get("description", ""))[:4900],
                                        "tags": meta.get("tags") or sn.get("tags", []), "categoryId": sn["categoryId"]}}
    for k in ("defaultLanguage", "defaultAudioLanguage"):
        if sn.get(k):
            body["snippet"][k] = sn[k]
    res = yt.videos().update(part="snippet", body=body).execute()
    return {"video_id": video_id, "title": res["snippet"]["title"], "tags": res["snippet"].get("tags", [])}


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
