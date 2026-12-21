"""Narration runtime from real word counts and the configured speaking speed.

    python3 estimate_runtime.py <narration_annotated.txt|clean.txt|script.json> [--lang hi] [--wpm 135]
Lines: "N. text" per line, or script.json lines. Reports total words, estimated mm:ss (with pause allowances for tags), the longest line and lines over the limit.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import TAGS, load_yaml, strip_tags


def read_lines(p: Path) -> list[str]:
    if p.suffix == ".json":
        return [x["line"] for x in json.loads(p.read_text(encoding="utf-8"))["lines"]]
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*\d+[.)]\s*(.+)$", ln)
        if m:
            out.append(m.group(1))
    return out


def estimate(lines: list[str], wpm: float, pauses: dict, max_line: float) -> dict:
    per = []
    for ln in lines:
        w = len(strip_tags(ln).split())
        pause = sum(pauses.get(t, 0.3) for t in TAGS.findall(ln))
        per.append(w / wpm * 60 + pause)
    total = sum(per)
    return {"lines": len(lines), "words": sum(len(strip_tags(x).split()) for x in lines), "wpm": wpm, "seconds": round(total, 1),
            "mmss": f"{int(total // 60)}:{int(total % 60):02d}", "longest_line_seconds": round(max(per), 1) if per else 0,
            "lines_over_limit": [i + 1 for i, s in enumerate(per) if s > max_line]}


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__); return 2
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "hi"
    cfg = load_yaml("narration.yaml")
    wpm = float(argv[argv.index("--wpm") + 1]) if "--wpm" in argv else cfg["languages"][lang]["words_per_minute"]
    r = estimate(read_lines(Path(argv[0])), wpm, cfg["pause_seconds"], cfg["max_line_seconds"])
    print(json.dumps(r, ensure_ascii=False))
    return 1 if r["lines_over_limit"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
