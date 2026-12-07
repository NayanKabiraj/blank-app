"""Keep the repository small: delete the saved videos of earlier days.

    python -m shorts.cleanup              # keep today and yesterday (KEEP_DAYS=1), delete older videos/<date>/ folders
    python -m shorts.cleanup --keep-days 0   # keep only today's
    python -m shorts.cleanup --dry-run    # only list what would go
    python -m shorts.cleanup --outputs    # after a video run: remove the untracked leftovers of rendering (see `outputs()`); tracked files are never touched

Only folders named like a date (videos/2026-11-16/) are touched, so voice samples and anything else under videos/ stay.
The workflow runs this before it commits, so each new run replaces the old files. Titles, descriptions and the topic
history live in data/ and are kept. Old videos remain in git history (a normal delete does not rewrite it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging
import os
import re
import shutil
import sys

from . import config

log = logging.getLogger("shorts.cleanup")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def old_folders(today: dt.date, keep_days: int) -> list:
    if not config.VIDEOS_DIR.is_dir():
        return []
    cutoff = today - dt.timedelta(days=keep_days)
    out = []
    for p in sorted(config.VIDEOS_DIR.iterdir()):
        if p.is_dir() and DATE.match(p.name):
            try:
                if dt.date.fromisoformat(p.name) < cutoff:
                    out.append(p)
            except ValueError:
                continue
    return out


OUTPUT_DIRS = ("output", "output_paperui", "output_claymation", "output_storybook", "output_director", "output_stockreel", "output_lineart", "output_anidoodle", "output_cinematic", "work", "renders")


def outputs() -> list:
    """Untracked leftovers of a render run that must not stay in the working tree: the output_* / work folders (gitignored or not), every __pycache__, and untracked files inside videos/<date>/ (dry-run copies).
    Tracked files are never listed, so videos the workflow committed are never removed here."""
    import subprocess
    root = config.ROOT
    out = []
    for name in OUTPUT_DIRS:
        p = root / name
        if p.is_dir():
            out.append(p)
    for p in root.rglob("__pycache__"):
        if ".git" not in p.parts and "node_modules" not in p.parts:
            out.append(p)
    try:
        untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "videos"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\n")
    except Exception:  # noqa: BLE001
        untracked = []
    for rel in untracked:
        f = root / rel
        if rel and f.is_file() and DATE.match(f.parent.name):
            out.append(f)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-days", type=int, default=int(os.getenv("KEEP_DAYS", "1")),
                    help="keep videos from the last N days besides today (default 1: today and yesterday)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--outputs", action="store_true", help="remove the untracked leftovers of a render run (output_* folders, work folders, __pycache__, dry-run copies in videos/<date>/)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.outputs:
        items = outputs()
        for p in items:
            log.info("%s %s", "Would remove" if args.dry_run else "Removing", p.relative_to(config.ROOT))
            if not args.dry_run:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
        if not items:
            log.info("Working tree already clean: no render leftovers")
        return 0
    gone = old_folders(dt.date.today(), args.keep_days)
    for p in gone:
        size = sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e6
        log.info("%s %s (%.1f MB)", "Would delete" if args.dry_run else "Deleting", p.relative_to(config.ROOT), size)
        if not args.dry_run:
            shutil.rmtree(p)
    if not gone:
        log.info("Nothing older than %d day(s) to delete", args.keep_days)
    return 0


if __name__ == "__main__":
    sys.exit(main())
