"""Teaser Shorts for the Echoes of Time wildlife films (owner, 23 Dec 2026): a vertical 9:16 cut of a film's own narrated lines.

The film is narrated by Videosly in three parts (the `narration` links of its film.json); a Short takes a few lines of the film (word for word,
so the facts are already checked), cuts them out of those mp4s with the film's own voice and music, crops the 16:9 picture to 9:16 around a
chosen x (0 = left edge, 0.5 = centre, 1 = right edge), burns the line as a caption, adds a hook title over the first seconds and an end card
that points to the full film. No MP4 is committed (rule 41).

    python -m shorts.echoshort build   spec.json OUT.mp4
    python -m shorts.echoshort publish spec.json OUT.mp4 [channel]

spec.json: {"film": "<path of the film.json>", "lines": [{"i": 0, "x": 0.5}, ...], "hook": {"l1","l2","hi"}, "end": {"l1","l2","hi","l3"},
            "title", "description", "tags": [...], "lang": "hi"}
Line i starts at the sum of the durations before it inside its part (parts are the thirds of `curiousdoc.groups`).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
HINDI = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"


def locate(film: dict, i: int) -> tuple[int, float, float]:
    """(part index, start second inside the part, duration) of film line i."""
    from .curiousdoc import groups
    d = line_durations(film)
    for p, (a, b) in enumerate(groups(len(d))):
        if a <= i < b:
            return p, round(sum(d[a:i]), 3), float(d[i])
    raise IndexError(i)


def line_durations(film: dict) -> list[float]:
    """Seconds per narration line (a film with `line_beats` has one duration per beat, several beats per line)."""
    d, lb = film["durations"], film.get("line_beats")
    if not lb:
        return list(d)
    out, k = [], 0
    for m in lb:
        out.append(round(sum(d[k:k + m]), 3))
        k += m
    return out


def line_text(film: dict, i: int) -> str:
    lb = film.get("line_beats") or [1] * len(film["beats"])
    return film["beats"][sum(lb[:i])]["text"]


def check(spec: dict, film: dict) -> list[str]:
    out = []
    lines = spec["lines"]
    if not 3 <= len(lines) <= 6:
        out.append(f"{len(lines)} lines (3-6)")
    ld = line_durations(film)
    total = sum(ld[x["i"]] for x in lines)
    if total > 52:
        out.append(f"{total:.1f} s of narration (a Short with the end card must stay under 60 s)")
    for x in lines:
        if not 0 <= x.get("x", 0.5) <= 1:
            out.append(f"line {x['i']}: x must be 0-1")
    for k in ("title", "description"):
        if not spec.get(k):
            out.append(f"no {k}")
    if len(spec.get("title", "")) > 65:
        out.append("title longer than 65 characters")
    if "youtu" not in spec.get("description", ""):
        out.append("the description must carry the full film's link")
    return out


def _wrap(draw, text: str, font, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def caption_png(text: str, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(HINDI, 60, layout_engine=ImageFont.Layout.RAQM)
    ls = _wrap(d, text, f, W - 140)[:4]
    h = int(len(ls) * 84)
    y0 = 1500 - h // 2
    d.rectangle((0, y0 - 24, W, y0 + h + 12), fill=(0, 0, 0, 150))
    for k, t in enumerate(ls):
        d.text((W // 2, y0 + k * 84), t, font=f, fill=(255, 255, 255), anchor="ma", stroke_width=4, stroke_fill=(0, 0, 0))
    im.save(out)


def card_png(rows: list[tuple[str, str, int, tuple]], out: Path, y0: int, band: bool = True) -> None:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fonts = []
    for text, kind, size, col in rows:
        path = HINDI if kind == "hi" else BLACK
        fo = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        while d.textlength(text, font=fo) > W - 90:
            size -= 4
            fo = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        fonts.append((text, fo, size, col))
    total = sum(int(s * 1.25) for _, _, s, _ in fonts)
    if band:
        d.rectangle((0, y0 - 40, W, y0 + total + 40), fill=(0, 0, 0, 150))
    y = y0
    for text, fo, size, col in fonts:
        d.text((W // 2, y), text, font=fo, fill=col, anchor="ma", stroke_width=7, stroke_fill=(0, 0, 0))
        y += int(size * 1.25)
    im.save(out)


def build(spec: dict, out: str | Path) -> Path:
    film = json.loads(Path(spec["film"]).read_text(encoding="utf-8"))
    problems = check(spec, film)
    if problems:
        raise SystemExit("SHORT NOT OK: " + "; ".join(problems))
    tmp = Path(tempfile.mkdtemp(prefix="echoshort_"))
    parts = {}
    for p, url in enumerate(film["narration"]):
        f = tmp / f"part{p}.mp4"
        subprocess.run(["curl", "-sfL", "-o", str(f), url], check=True)
        parts[p] = f
    segs, caps = [], []
    t = 0.0
    for n, x in enumerate(spec["lines"]):
        p, start, dur = locate(film, x["i"])
        seg = tmp / f"s{n}.mp4"
        cx = x.get("x", 0.5)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", f"{dur:.3f}", "-i", str(parts[p]),
                        "-vf", f"scale=-2:{H},crop={W}:{H}:(iw-{W})*{cx}:0,setsar=1,fps=30",
                        "-af", "aresample=48000", "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-c:a", "aac", "-ar", "48000", str(seg)], check=True)
        segs.append(seg)
        cap = tmp / f"c{n}.png"
        caption_png(line_text(film, x["i"]), cap)
        caps.append((cap, t, t + dur))
        t += dur
    lst = tmp / "l.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    body = tmp / "body.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(body)], check=True)
    inputs = ["-i", str(body)]
    end = spec.get("end")
    tail = 3.5 if end else 0
    flt, last, k = [], "0:v", 1
    if end:
        flt.append(f"[0:v]tpad=stop_mode=clone:stop_duration={tail}[vt]")     # pad first so the end card sits on a clean last frame
        last = "vt"
    hook = spec.get("hook")
    if hook:
        hp = tmp / "hook.png"
        rows = [(hook["l1"], "en", 130, (255, 215, 0)), (hook["l2"], "en", 130, (255, 255, 255))]
        if hook.get("hi"):
            rows.append((hook["hi"], "hi", 80, (255, 215, 0)))
        card_png(rows, hp, 420)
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
        card_png(rows, ep, 700)
        inputs += ["-i", str(ep)]
        flt.append(f"[{last}][{k}:v]overlay=0:0:enable='gte(t,{t:.2f})'[v{k}]")
        last, k = f"v{k}", k + 1
    af = f"[0:a]apad=pad_dur={tail}[a]" if end else "[0:a]anull[a]"
    flt.append(af)
    out = Path(out)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", f"[{last}]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                    str(out)], check=True)
    return out


def publish(spec: dict, video: Path, channel: str = "main") -> dict:
    from types import SimpleNamespace
    from . import upload
    script = SimpleNamespace(title=spec["title"], description=spec["description"], tags=list(spec.get("tags", [])))
    vid = upload.upload(Path(video), script, spec.get("lang", "hi"), short=True, description=spec["description"],
                        privacy="private", synthetic=True, channel=channel)
    return {"video_id": vid, "url": f"https://youtube.com/shorts/{vid}", "channel": channel}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("build", "publish", "check"):
        print(__doc__)
        return 2
    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    if argv[0] == "check":
        film = json.loads(Path(spec["film"]).read_text(encoding="utf-8"))
        print("\n".join(check(spec, film)) or "SHORT OK")
        return 0
    if argv[0] == "build":
        print(build(spec, argv[2]))
        return 0
    print(json.dumps(publish(spec, Path(argv[2]), argv[3] if len(argv) > 3 else "main"), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
