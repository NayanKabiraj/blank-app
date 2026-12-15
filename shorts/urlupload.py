"""Upload a finished video from a link (owner request, 12 Dec 2026): the Rupkothar Rannaghor Shorts are assembled in Videosly, but Videosly cannot post to
that channel, so the runner downloads the Videosly MP4 and uploads it with the channel's own sign-in. No video file is ever committed (rule 41).

    python -m shorts.urlupload <channel> <video_url> meta.json [recipe_job.json]
    meta.json: {"title": ..., "description": ..., "tags": [...], "lang": "bn", "privacy": "public", "topic": "..."}

With a recipe job (owner, 14 Dec 2026) the video is finished by shorts/recipecard.py first: the stage ingredient lists top-left, the full recipe card at
the end and levelled sound. A public upload is released at the channel's next free slot (YouTube's own publishAt, shorts/schedule.py); the AI label is on. The result is remembered
in data/urlupload/history.json (date, channel, topic, title, video id, release time) so topics are never repeated.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse

from . import config

ALLOWED_HOSTS = {"assets.videosly.ai"}          # only finished Videosly exports; nothing else is fetched
HISTORY = config.DATA_DIR / "urlupload" / "history.json"


def check_url(url: str) -> str:
    u = urlparse(url)
    if u.scheme != "https" or u.hostname not in ALLOWED_HOSTS or not u.path.endswith(".mp4"):
        raise ValueError(f"only https MP4 links from {', '.join(sorted(ALLOWED_HOSTS))} are uploaded, not {url[:80]}")
    return url


def check_meta(meta: dict) -> dict:
    if not (meta.get("title") and meta.get("description")):
        raise ValueError("meta needs a title and a description")
    if not 5 <= len(meta.get("tags") or []) <= 8:
        raise ValueError("meta needs 5-8 tags (rule 12)")
    if meta.get("privacy", "public") not in ("public", "private"):
        raise ValueError("privacy must be public or private")
    return meta


def remember(entry: dict, path: Path = HISTORY) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    hist = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    hist.append(entry)
    path.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def level_sound(src: Path, dst: Path) -> Path:
    """Every upload gets the narration at a normal level (loudnorm to -14 LUFS, picture untouched): the 15 Dec 2026 Bengali hacks Short came out at -24.9 LUFS, too quiet to hear."""
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    return dst


def run(channel: str, url: str, meta: dict, recipe_job: dict | None = None) -> dict:
    import requests
    from . import schedule, upload
    check_url(url)
    check_meta(meta)
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "video.mp4"
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(f, "wb") as out:
                for chunk in r.iter_content(1 << 20):
                    out.write(chunk)
        if f.stat().st_size < 100_000:
            raise ValueError("the downloaded file is too small to be a video")
        if recipe_job:
            from . import recipecard
            f = recipecard.build(recipe_job, f, Path(tmp) / "finished.mp4")      # also levels the sound
        else:
            f = level_sound(f, Path(tmp) / "leveled.mp4")
        if os.environ.get("URLUPLOAD_DRY") == "1":          # a check run: build the finished video and report it, upload nothing
            import subprocess
            dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], text=True).strip()
            return {"dry_run": True, "built": bool(recipe_job), "duration_s": float(dur), "bytes": f.stat().st_size}
        slot = schedule.publish_at(meta.get("privacy", "public"), channel)      # the same slot upload() is about to take
        script = SimpleNamespace(title=meta["title"], description=meta["description"], tags=list(meta["tags"]))
        vid = upload.upload(f, script, meta.get("lang", "en"), short=True, description=meta["description"],
                            privacy=meta.get("privacy", "public"), synthetic=True, channel=channel)
    res = {"video_id": vid, "url": f"https://youtube.com/shorts/{vid}", "channel": channel, "release": slot.isoformat() if slot else None}
    remember({"date": dt.date.today().isoformat(), "channel": channel, "topic": meta.get("topic", ""), "title": meta["title"], **res})
    return res


def main() -> int:
    if len(sys.argv) not in (4, 5):
        print(__doc__)
        return 2
    meta = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    job = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8")) if len(sys.argv) == 5 else None
    print(json.dumps(run(sys.argv[1], sys.argv[2], meta, job), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
