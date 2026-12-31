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
import re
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


def framing(x: dict, dur: float) -> str:
    """The 9:16 view of a line. "x" is one crop position for the whole line; "shots" is a list of [seconds, centre 0-1, width 0-1] in cut order: a width of 0.316 fills the
    screen, a wider one (two subjects in one picture) stands in the middle over a blurred copy of itself."""
    if not x.get("shots"):
        return f"[0:v]scale=-2:{H},crop={W}:{H}:(iw-{W})*{x.get('x', 0.5)}:0,setsar=1,fps=30[o]"
    flt, t = [f"[0:v]split={len(x['shots'])}" + "".join(f"[i{k}]" for k in range(len(x["shots"])))], 0.0
    for k, (sec, c, w) in enumerate(x["shots"]):
        e = t + sec if k < len(x["shots"]) - 1 else dur + 1
        cut = f"[i{k}]trim={t:.3f}:{e:.3f},setpts=PTS-STARTPTS"
        w = max(w, 0.3164)
        left = min(max(c - w / 2, 0), 1 - w)
        view = f"crop=iw*{w:.4f}:ih:iw*{left:.4f}:0,scale={W}:-2"
        flt.append(f"{cut},{view},crop={W}:{H},setsar=1,fps=30[p{k}]" if w < 0.32 else
                   f"{cut},split[a{k}][b{k}];[a{k}]scale=-2:{H},crop={W}:{H}:(iw-{W})*{c}:0,gblur=sigma=38,eq=brightness=-0.12[g{k}];[b{k}]{view}[f{k}];[g{k}][f{k}]overlay=0:(H-h)*0.42,setsar=1,fps=30[p{k}]")
        t += sec
    return ";".join(flt) + ";" + "".join(f"[p{k}]" for k in range(len(x["shots"]))) + f"concat=n={len(x['shots'])}:v=1[o]"


def captions(film: dict, i: int, dur: float) -> list[tuple[str, float, float]]:
    """(text, start, end) inside line i. A beat that knows its "voice" [lead, seconds] gets one sentence at a time, timed by its share of the letters; others show the whole line."""
    lb = film.get("line_beats") or [1] * len(film["beats"])
    beat = film["beats"][sum(lb[:i])]
    if not beat.get("voice"):
        return [(E.line_text(film, i), 0.0, dur)]
    parts = [p.strip() for p in re.findall(r"[^।?]+[।?]?", beat["text"]) if p.strip()]
    lead, v = beat["voice"]
    w = [len(p) + 6 for p in parts]                 # the pause after a sentence counts as about six letters
    ends = [lead + v * sum(w[:k + 1]) / sum(w) for k in range(len(w))]
    return [(p, 0.0 if k == 0 else ends[k - 1], dur if k == len(parts) - 1 else ends[k]) for k, p in enumerate(parts)]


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
        if n == len(spec["lines"]) - 1:
            dur = round(dur - 0.12, 3)              # never a frame of the next scene under the end card
        seg = tmp / f"s{n}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", f"{dur:.3f}", "-i", str(film_mp4),
                        "-filter_complex", framing(x, dur),
                        "-map", "[o]", "-map", "0:a", "-af", "aresample=48000", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-ar", "48000", str(seg)], check=True)
        segs.append(seg)
        for k, (text, a, b) in enumerate(captions(film, x["i"], dur)):
            cap = tmp / f"c{n}_{k}.png"
            E.caption_png(text, cap)
            caps.append((cap, t + a, t + b))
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
        flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a + (max(0, 3.0 - a) if hook else 0):.2f},{b:.2f})'[v{k}]")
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
