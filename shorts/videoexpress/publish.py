"""Publish a finished VideoExpress story video to the owner's story channel (YouTube channel "storybook" = StorySutra, own sign-in).

    python -m shorts.videoexpress.publish --video final.mp4 --job job.json [--channel storybook] [--queue]

Title, description and tags come from the job's `upload` block (Claude writes them with the storyboard). The upload carries YouTube's synthetic-content label, the release is spaced
like every other public upload (shorts/schedule.py), and with --queue the video is only put in videos/unpublished/ (the flush-queue workflow uploads it)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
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
    story = " ".join((sc.get("narration") or "").strip() for sc in job.get("scenes", [])).strip()
    if story:
        desc += "\n\nThe story: " + story
    tags = list(up.get("tags") or [])
    return SimpleNamespace(title=title, description=desc, tags=tags)


def thumbnail_from(video: Path, out: Path, at: float = 3.0) -> Path | None:
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(at), "-i", str(video), "-frames:v", "1", "-q:v", "3", str(out)], capture_output=True, text=True)
    return out if p.returncode == 0 and out.exists() else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--video", required=True)
    ap.add_argument("--job", required=True)
    ap.add_argument("--channel", default="storybook")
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
    video = Path(a.video)
    if not video.exists() or video.stat().st_size < 100000:
        print("The video file is missing or too small:", video)
        return 2
    from .. import pending
    script = script_from(job)
    thumb = thumbnail_from(video, video.with_suffix(".thumb.jpg"))
    today = dt.date.today().isoformat()
    if a.queue:
        folder = pending.enqueue(video, script, "en", True, script.description, None, job["title"], today, "", thumb, True, a.channel)
        print("QUEUED:", folder)
        return 0 if folder else 1
    res = pending.publish(video, script, "en", True, script.description, None, job["title"], today, thumb, True, a.channel)
    print("PUBLISH RESULT:", json.dumps(res))
    return 0 if res.get("video_id") or res.get("queued") else 1


if __name__ == "__main__":
    sys.exit(main())
