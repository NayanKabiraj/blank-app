"""Teaser Shorts cut from a FINISHED film mp4 (owner, 30 Dec 2026): works for every film route, including the text-to-video films whose picture exists only in the finished mp4.

    python -m shorts.filmshort check spec.json
    python -m shorts.filmshort build spec.json film.mp4 OUT.mp4
    python -m shorts.filmshort publish spec.json OUT.mp4 [channel]

spec.json: {"film": "<film.json path>", "lines": [{"i": line index, "x": 0.5}, ...], "hook": {...}, "end": {...}, "title", "description", "tags", "lang"}
A line is one narration line of the film (`line_beats` beats); its start and length come from the film's own durations (stretched by `voice_tempo` as docfilm does), so the cut
takes the film's picture, voice, clip sound and music exactly as published. The 16:9 picture is cropped to 9:16 around x (0 left, 0.5 centre, 1 right), the line is burned in as a
caption, a hook title covers the first 3 s and an end card points to the full film. Cards, captions and the upload come from `shorts/echoshort.py`. No MP4 is committed (rule 41).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from . import echoshort as E

W, H = E.W, E.H


def line_span(film: dict, i: int) -> tuple[float, float]:
    """(start second in the film mp4, duration) of line i."""
    tempo = float(film.get("voice_tempo", 1.0)) or 1.0
    d = [x / tempo for x in film["durations"]]
    lb = film.get("line_beats") or [1] * len(d)
    k0 = sum(lb[:i])
    return round(sum(d[:k0]), 3), round(sum(d[k0:k0 + lb[i]]), 3)


def check(spec: dict, film: dict) -> list[str]:
    out = []
    lines = spec["lines"]
    if not 2 <= len(lines) <= 4:
        out.append(f"{len(lines)} lines (2-4)")
    total = sum(line_span(film, x["i"])[1] for x in lines)
    if total > 54:
        out.append(f"{total:.1f} s of film (a Short with the end card must stay under 60 s)")
    for k in ("title", "description"):
        if not spec.get(k):
            out.append(f"no {k}")
    if len(spec.get("title", "")) > 65:
        out.append("title longer than 65 characters")
    if "youtu" not in spec.get("description", ""):
        out.append("the description must carry the full film's link")
    return out


def build(spec: dict, film_mp4: str | Path, out: str | Path) -> Path:
    film = json.loads(Path(spec["film"]).read_text(encoding="utf-8"))
    problems = check(spec, film)
    if problems:
        raise SystemExit("SHORT NOT OK: " + "; ".join(problems))
    tmp = Path(tempfile.mkdtemp(prefix="filmshort_"))
    segs, caps, t = [], [], 0.0
    for n, x in enumerate(spec["lines"]):
        start, dur = line_span(film, x["i"])
        cx = x.get("x", 0.5)
        seg = tmp / f"s{n}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", f"{dur:.3f}", "-i", str(film_mp4),
                        "-vf", f"scale=-2:{H},crop={W}:{H}:(iw-{W})*{cx}:0,setsar=1,fps=30",
                        "-af", "aresample=48000", "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-c:a", "aac", "-ar", "48000", str(seg)], check=True)
        segs.append(seg)
        cap = tmp / f"c{n}.png"
        E.caption_png(E.line_text(film, x["i"]), cap)
        caps.append((cap, t, t + dur))
        t += dur
    lst = tmp / "l.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    body = tmp / "body.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(body)], check=True)
    inputs, end, tail = ["-i", str(body)], spec.get("end"), (3.5 if spec.get("end") else 0)
    flt, last, k = [], "0:v", 1
    if end:
        flt.append(f"[0:v]tpad=stop_mode=clone:stop_duration={tail}[vt]")
        last = "vt"
    hook = spec.get("hook")
    if hook:
        hp = tmp / "hook.png"
        rows = [(hook["l1"], "en", 130, (255, 215, 0)), (hook["l2"], "en", 130, (255, 255, 255))]
        if hook.get("hi"):
            rows.append((hook["hi"], "hi", 80, (255, 215, 0)))
        E.card_png(rows, hp, 420)
        inputs += ["-i", str(hp)]
        flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,0,3)'[v{k}]")
        last, k = f"v{k}", k + 1
    for cap, a, b in caps:
        inputs += ["-i", str(cap)]
        flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a + (3.0 if hook and a == 0 else 0):.2f},{b:.2f})'[v{k}]")
        last, k = f"v{k}", k + 1
    if end:
        ep = tmp / "end.png"
        rows = [(end["l1"], "en", 100, (255, 255, 255)), (end["l2"], "en", 140, (255, 215, 0))]
        if end.get("hi"):
            rows.append((end["hi"], "hi", 90, (255, 255, 255)))
        if end.get("l3"):
            rows.append((end["l3"], "en", 48, (255, 255, 255)))
        E.card_png(rows, ep, 700)
        inputs += ["-i", str(ep)]
        flt.append(f"[{last}][{k}:v]overlay=0:0:enable='gte(t,{t:.2f})'[v{k}]")
        last, k = f"v{k}", k + 1
    flt.append(f"[0:a]apad=pad_dur={tail}[a]" if end else "[0:a]anull[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", f"[{last}]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    return Path(out)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "build", "publish"):
        print(__doc__)
        return 2
    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    if argv[0] == "check":
        film = json.loads(Path(spec["film"]).read_text(encoding="utf-8"))
        print("\n".join(check(spec, film)) or "SHORT OK")
        return 0
    if argv[0] == "build":
        print(build(spec, argv[2], argv[3]))
        return 0
    print(json.dumps(E.publish(spec, Path(argv[2]), argv[3] if len(argv) > 3 else "main"), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
