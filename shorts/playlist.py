"""Add an uploaded video to a named playlist on the channel, creating the playlist the first time (owner request 11 Dec 2026: "Dida's Village Kitchen" on StorySutra).

It needs the YouTube "manage" permission (scope youtube), which tokens authorized before 11 Dec 2026 do not have. Without it, nothing fails:
the upload stands, and the result says the playlist step is waiting for the owner to authorize again (`python -m shorts.ytauth banner`).
Quota: list 1 unit, create 50, add 50."""
from __future__ import annotations

import logging

from . import ytauth

log = logging.getLogger(__name__)
SCOPES = ["https://www.googleapis.com/auth/youtube"]


def add(video_id: str, title: str, channel: str = "storybook", description: str = "") -> dict:
    """{"playlist_id", "created"} when the video was added; {"error", "reason"} otherwise (never raises)."""
    try:
        from googleapiclient.discovery import build
        yt = build("youtube", "v3", credentials=ytauth.credentials("en", SCOPES, channel), cache_discovery=False)
        pid, created, token = None, False, None
        while pid is None:
            res = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token).execute()
            pid = next((p["id"] for p in res.get("items", []) if p["snippet"]["title"].strip().lower() == title.strip().lower()), None)
            token = res.get("nextPageToken")
            if not token:
                break
        if pid is None:
            body = {"snippet": {"title": title, "description": description}, "status": {"privacyStatus": "public"}}
            pid = yt.playlists().insert(part="snippet,status", body=body).execute()["id"]
            created = True
            log.warning("PLAYLIST created: %s (%s)", title, pid)
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}).execute()
        log.warning("PLAYLIST: %s added to %s", video_id, title)
        return {"playlist_id": pid, "created": created}
    except Exception as e:  # noqa: BLE001
        kind = ytauth.classify(e)
        low = str(e).lower()
        if kind in ("scope", "auth") or "invalid_scope" in low or "scope" in low:
            msg = ("the playlist needs the YouTube 'manage' permission: authorize the channel once more "
                   "(python -m shorts.ytauth banner); the video itself is uploaded")
        else:
            msg = str(e)[:200]
        log.warning("PLAYLIST NOT UPDATED (%s): %s", kind, msg)
        return {"error": msg, "reason": kind}
