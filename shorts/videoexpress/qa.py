"""Quality-check material for a finished video, small enough to keep in the repository: a contact sheet of 7 frames and a one-line audio/length report.

    python -m shorts.videoexpress.qa video.mp4 outdir

The video itself is never kept once it is published (owner instruction, 9 Dec 2026): the workflow deletes it after the upload and pushes only these sheets (and the recipe card) to the branch
`videoexpress-out`, so the frames can be inspected (character drift, duplicated animals, garbled shapes, labels) without storing the video."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def duration(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def audio_report(video: Path) -> dict:
    p = subprocess.run(["ffmpeg", "-i", str(video), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
    x = re.search(r"max_volume:\s*(-?[\d.]+) dB", p.stderr)
    return {"mean_db": float(m.group(1)) if m else None, "max_db": float(x.group(1)) if x else None}


def make(video: Path, outdir: Path, frames: int = 7) -> tuple[Path, Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    total = duration(video)
    stem = video.stem.replace("_final", "")
    sheet = outdir / f"{stem}_sheet.jpg"
    times = [max(0.5, total * (i + 0.5) / frames) for i in range(frames)]
    inputs, chains = [], []
    for i, t in enumerate(times):
        inputs += ["-ss", f"{t:.2f}", "-i", str(video)]
        chains.append(f"[{i}:v]scale=210:-1[f{i}]")
    filt = ";".join(chains) + ";" + "".join(f"[f{i}]" for i in range(frames)) + f"hstack=inputs={frames}[out]"
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt, "-map", "[out]", "-frames:v", "1", "-q:v", "4", str(sheet)], capture_output=True, text=True)
    if p.returncode != 0 or not sheet.exists():
        raise RuntimeError("contact sheet failed: " + p.stderr[-300:])
    a = audio_report(video)
    report = outdir / f"{stem}_report.txt"
    report.write_text(f"{stem}: {total:.1f} s, mean volume {a['mean_db']} dB, max {a['max_db']} dB, {video.stat().st_size / 1e6:.0f} MB (video not kept after publishing)\n", encoding="utf-8")
    return sheet, report


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    sheet, report = make(Path(argv[0]), Path(argv[1]))
    print("QA:", sheet, report)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
