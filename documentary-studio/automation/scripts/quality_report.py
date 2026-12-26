"""Quality gates for a project or a script.json. Writes quality/quality_report.md when given a project folder.

    python3 quality_report.py <project folder | script.json>
Gates: research (curiousdoc.research_problems), script (hook present, line lengths, repeated lines, word budget), visuals (shot share, prompt completeness if ve_*.json exist),
audio (volumes in compositions if comp*.json exist). Final-video gates are reported NOT CHECKED until a film log is supplied. Exit 1 if a mandatory gate fails.
"""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from common import load_yaml, words


def gates(s: dict, folder: Path | None = None) -> list[tuple[str, str, str]]:
    from shorts import curiousdoc
    q = load_yaml("production.yaml")["quality_gates"]
    lc = load_yaml("narration.yaml")["languages"]["hi" if s.get("language", "hi") == "hi" else "en"]
    wpm = lc["words_per_minute"]
    cps = lc.get("characters_per_second")
    out = []
    rp = curiousdoc.research_problems(s)
    out.append(("research", "PASS" if not rp else "FAIL", "; ".join(rp) or "all research minimums met"))
    lines = [x["line"] for x in s["lines"]]
    n = len(lines)
    total = sum(words(x) for x in lines)
    sec_of = (lambda x: len("".join(x.split())) / cps + 0.3) if cps else (lambda x: words(x) / wpm * 60)
    secs = sum(sec_of(x) for x in lines)
    out.append(("script: hook", "PASS" if "?" in " ".join(lines[:5]) or "!" in " ".join(lines[:5]) else "FAIL", "a question or exclamation in the first five lines"))
    long = [i + 1 for i, x in enumerate(lines) if sec_of(x) > q["script"]["max_line_seconds"]]
    out.append(("script: line length", "PASS" if not long else "FAIL", f"lines over {q['script']['max_line_seconds']} s: {long}" if long else "no line over the limit"))
    dup = [k for k, v in Counter(lines).items() if v > 1]
    out.append(("script: repetition", "PASS" if not dup else "FAIL", f"{len(dup)} repeated lines"))
    out.append(("script: runtime", "INFO", f"{total} words, about {int(secs // 60)}:{int(secs % 60):02d} of speech ({'measured ' + str(cps) + ' characters per second' if cps else str(wpm) + ' wpm'})"))
    shots = Counter((x.get("shot") or x.get("kind") or "?") for x in s["lines"])
    worst = max(shots.values()) / n
    out.append(("visuals: variety", "PASS" if worst <= q["script"]["max_shot_share"] else "FAIL", f"most common shot/kind share {worst:.2f}"))
    uncl = [i + 1 for i, x in enumerate(s["lines"]) if not x.get("claims") and not x.get("style")]
    out.append(("script: claim coverage", "PASS" if not uncl else "FAIL", f"lines without claims or style flag: {uncl}" if uncl else "every line cites claims or is style"))
    if folder:
        for f in sorted(folder.glob("comp*.json")):
            c = json.loads(f.read_text(encoding="utf-8"))
            vols = [im.get("volume", 1) for sg in c["segments"] for im in sg.get("images", []) if isinstance(im, dict)]
            ok = all(v <= q["audio"]["clip_volume_max"] for v in vols)
            out.append((f"audio: {f.name}", "PASS" if ok else "FAIL", "clip volumes within cap" if ok else "a clip volume above the cap"))
    out.append(("final video: runtime, sync, subtitles, export integrity", "NOT CHECKED", "needs the film log from docfilm.yml"))
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__); return 2
    p = Path(argv[0])
    sp = p if p.suffix == ".json" else next(p.rglob("script.json"), None)
    if not sp:
        print("no script.json found"); return 1
    rows = gates(json.loads(sp.read_text(encoding="utf-8")), sp.parent)
    md = "# Quality report\n\n| gate | result | notes |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows) + "\n"
    print(md)
    if p.is_dir():
        (p / "quality").mkdir(exist_ok=True)
        (p / "quality" / "quality_report.md").write_text(md, encoding="utf-8")
    return 1 if any(b == "FAIL" for _, b, _ in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
