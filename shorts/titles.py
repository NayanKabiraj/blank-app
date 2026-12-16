"""Unique titles (owner, 16 Dec 2026, after YouTube Studio flagged two StorySutra Shorts with the identical title
"रसोई के 5 बचत वाले नुस्खे | Kitchen Tips in Hindi"): a new upload may not reuse a title already used on the same channel group.

Sources of used titles: the repository's own records (data/videoexpress, data/videosly, data/urlupload, data/docfilm histories),
`data/titles_used.json` (titles of uploads the records miss, e.g. Videosly posts) and `--also FILE` (one title per line: the daily
run writes the channel's recent titles there from `vidiq_channel_videos` before checking).

    python3 -m shorts.titles check job.json [job2.json ...] [--also titles.txt]
    python3 -m shorts.titles list
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DATA = Path("data")
RECORDS = ("videoexpress/history.json", "videosly/history.json", "urlupload/history.json", "docfilm/history.json")


def norm(title: str) -> str:
    """Lower-case, hashtags and punctuation dropped, spaces collapsed: two titles that differ only in hashtags are the same title."""
    t = re.sub(r"\s#\S+", " ", title or "")
    t = re.sub(r"[^\wऀ-ॿঀ-৿]+", " ", t.lower())
    return " ".join(t.split())


def used(also: list[str] | None = None, root: Path = DATA) -> set[str]:
    out: set[str] = set()
    for rel in RECORDS:
        p = root / rel
        if p.exists():
            try:
                rows = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            for r in rows if isinstance(rows, list) else []:
                if isinstance(r, dict) and r.get("title"):
                    out.add(norm(r["title"]))
    extra = root / "titles_used.json"
    if extra.exists():
        out |= {norm(t) for t in json.loads(extra.read_text(encoding="utf-8")) if isinstance(t, str)}
    out |= {norm(t) for t in also or []}
    out.discard("")
    return out


def job_title(job: dict) -> str:
    return ((job.get("upload") or {}).get("title") or job.get("title") or "").strip()


def problems(job: dict, also: list[str] | None = None, root: Path = DATA) -> list[str]:
    t = job_title(job)
    if t and norm(t) in used(also, root):
        return [f"the title {t!r} was already used: name this video's own hack or story twist so every upload is distinct"]
    return []


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("check", "list"):
        print(__doc__)
        return 2
    also: list[str] = []
    if "--also" in argv:
        i = argv.index("--also")
        also = [x.strip() for x in Path(argv[i + 1]).read_text(encoding="utf-8").splitlines() if x.strip()]
        argv = argv[:i] + argv[i + 2:]
    if argv[0] == "list":
        print("\n".join(sorted(used(also))))
        return 0
    bad = 0
    for f in argv[1:]:
        for p in problems(json.loads(Path(f).read_text(encoding="utf-8")), also):
            print(f"{f}: {p}")
            bad += 1
    print("TITLES OK" if not bad else f"{bad} duplicate title(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
