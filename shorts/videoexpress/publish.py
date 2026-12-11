"""Publish a finished VideoExpress story video to the owner's story channel (YouTube channel "storybook" = StorySutra, own sign-in).

    python -m shorts.videoexpress.publish --video final.mp4 --job job.json [--channel storybook] [--queue]

Title, description and tags come from the job's `upload` block (Claude writes them with the storyboard). The upload carries YouTube's synthetic-content label, the release is spaced
like every other public upload (shorts/schedule.py), and with --queue the video is only put in videos/unpublished/ (the flush-queue workflow uploads it)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

DISCLOSURE = "A fictional story. The pictures and the narration were made with AI tools."


def script_from(job: dict) -> SimpleNamespace:
    up = job.get("upload") or {}
    title = (up.get("title") or job["title"]).strip()
    desc = (up.get("description") or "").strip()
    if DISCLOSURE.lower() not in desc.lower():
        desc = (desc + "\n\n" if desc else "") + DISCLOSURE
    if job.get("recipe"):
        from . import recipe as R
        desc += "\n\n" + R.card_markdown(job["recipe"]).replace("# ", "", 1)
    else:
        story = " ".join((sc.get("narration") or "").strip() for sc in job.get("scenes", [])).strip()
        if story:
            desc += "\n\nThe story: " + story
    tags = list(up.get("tags") or [])
    if up.get("hashtags"):                                   # contextual hashtags (shorts/contextual.py) go last, where YouTube reads them
        for h in up["hashtags"]:
            desc = desc.replace(h, "")
        desc = re.sub(r"\n{3,}", "\n\n", desc).rstrip() + "\n\n" + " ".join(up["hashtags"])
    return SimpleNamespace(title=title, description=desc, tags=tags)


def thumbnail_from(video: Path, out: Path, at: float = 3.0) -> Path | None:
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(at), "-i", str(video), "-frames:v", "1", "-q:v", "3", str(out)], capture_output=True, text=True)
    return out if p.returncode == 0 and out.exists() else None


def _remember(job: dict, channel: str, res: dict, today: str) -> None:
    """Topic memory for the research: data/videoexpress/history.json (read it before choosing a story or topic; never repeat)."""
    path = Path("data/videoexpress/history.json")
    try:
        hist = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    except Exception:  # noqa: BLE001
        hist = []
    title = (job.get("upload") or {}).get("title") or job["title"]
    if any(h.get("date") == today and h.get("title") == title for h in hist):          # a retried run records a video once
        return
    hist.append({"date": today, "title": title, "topic": job.get("topic") or job["title"], "kind": job.get("kind", "story"),
                 "domain": job.get("domain", ""), "channel": channel, "characters": [c.get("name") for c in job.get("characters", [])],
                 "video_id": res.get("video_id"), "queued": res.get("queued"), **({"route": res["route"]} if res.get("route") else {}),
                 **({"playlist": job["playlist"]} if job.get("playlist") else {})})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--video", required=True)
    ap.add_argument("--job", required=True)
    ap.add_argument("--channel", default="", help="YouTube channel key; default: the job's own `channel` (main = CuriousLoop, storybook = StorySutra), else storybook")
    ap.add_argument("--queue", action="store_true", help="only queue the video (videos/unpublished/), do not upload now")
    a = ap.parse_args(argv)
    from . import plan
    job = plan.load(a.job)
    problems = plan.validate(job)
    if problems:
        print("JOB PROBLEMS:", *problems, sep="\n  ")
        return 2
    if not job.get("upload"):
        print("The job has no `upload` block (title, description, tags): Claude writes it with the storyboard.")
        return 2
    short = job.get("ratio") == "9:16"          # a landscape documentary is a normal video; a vertical one is a Short
    channel = a.channel or job.get("channel") or "storybook"
    privacy = job.get("privacy") or None            # "private" keeps a review-gated topic private (CLAUDE.md rules 36 and 38)
    video = Path(a.video)
    if not video.exists() or video.stat().st_size < 100000:
        print("The video file is missing or too small:", video)
        return 2
    from .. import pending
    script = script_from(job)
    thumb = thumbnail_from(video, video.with_suffix(".thumb.jpg"))
    today = dt.date.today().isoformat()
    if a.queue:
        folder = pending.enqueue(video, script, "en", short, script.description, privacy, job["title"], today, "", thumb, True, channel)
        print("QUEUED:", folder)
        return 0 if folder else 1
    res = pending.publish(video, script, "en", short, script.description, privacy, job["title"], today, thumb, True, channel)
    if res.get("video_id") and job.get("playlist"):            # a series playlist (e.g. "VillageCookingStories"); never blocks the upload
        from .. import playlist
        res["playlist"] = playlist.add(res["video_id"], job["playlist"], channel, job.get("playlist_description", ""))
    print("PUBLISH RESULT:", json.dumps(res))
    _remember(job, channel, res, today)
    return 0 if res.get("video_id") or res.get("queued") else 1


if __name__ == "__main__":
    sys.exit(main())
