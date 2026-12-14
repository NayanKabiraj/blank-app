"""Recipe Short finishing for Rupkothar Rannaghor (owner request, 14 Dec 2026): "the video sound is overpowering the narration; show the recipe list at each
stage in the top-left corner; give the full recipe and making process at the end; say at the start to watch till the end for the full recipe".

Videosly assembles the narrated Short (clips nearly muted, no extra sounds); this module then, on the upload runner (upload-url.yml, input recipe_job):
  * draws each stage's ingredient list with quantities in a box in the TOP-LEFT corner (job scenes[i]["overlay"], one line per item);
  * draws the full recipe card (job["card"]: title, servings, ingredients, steps) over the last segment and holds it a few seconds longer;
  * levels the sound so the narration sits on top (loudnorm to -14 LUFS).

    python -m shorts.recipecard check job.json
    python -m shorts.recipecard build job.json in.mp4 out.mp4

The job carries `durations`: the Videosly segment lengths in seconds (videosly_open_video), one per segment = len(scenes) + 1 (the end-card segment).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOLD = 6.0                 # extra seconds the end card stays on screen after the narration ends
SANS, SERIF = "Noto Sans Bengali", "Noto Serif Bengali"
CTA_DELAY = 2.5            # the like/share/subscribe box appears after the viewer has seen the recipe card
CTA = [("রেসিপিটা কাজে লাগলে ", "লাইক", " করুন"),            # (before, action word in gold, after); card["cta"] overrides it
       ("যিনি রাঁধতে ভালোবাসেন, তাঁকে ", "শেয়ার", " করুন"),
       ("রোজ নতুন রান্না পেতে ", "সাবস্ক্রাইব", " করুন")]


def check(job: dict) -> list[str]:
    p = []
    sc, card, d = job.get("scenes") or [], job.get("card") or {}, job.get("durations") or []
    if not sc:
        p.append("no scenes")
    for i, s in enumerate(sc):
        if not s.get("overlay"):
            p.append(f"scene {i + 1}: no overlay lines (the top-left stage list)")
        elif len(s["overlay"]) > 7:
            p.append(f"scene {i + 1}: {len(s['overlay'])} overlay lines, at most 7 fit")
    for k in ("title", "ingredients", "steps"):
        if not card.get(k):
            p.append(f"card needs {k}")
    if d and len(d) != len(sc) + 1:
        p.append(f"{len(d)} durations for {len(sc)} scenes + the end card (need {len(sc) + 1})")
    if not d:
        p.append("durations missing (read them with videosly_open_video)")
    return p


def _ts(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _esc(s: str) -> str:
    return s.replace("\\", "").replace("{", "(").replace("}", ")")


def ass(job: dict, w: int, h: int) -> str:
    """The subtitle file: one top-left box per stage, then the full-screen recipe card."""
    d = job["durations"]
    starts = [sum(d[:i]) for i in range(len(d))]
    end = sum(d) + HOLD
    s = round(w / 1080, 3)
    styles = [
        f"Style: stage,{SANS},{int(40 * s)},&H00FFFFFF,&H00FFFFFF,&H50000000,&H50000000,1,0,0,0,100,100,0,0,3,{int(14 * s)},0,7,{int(36 * s)},{int(300 * s)},{int(70 * s)},1",
        f"Style: ctitle,{SERIF},{int(66 * s)},&H0000D7FF,&H00FFFFFF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,{int(4 * s)},0,8,{int(60 * s)},{int(60 * s)},{int(120 * s)},1",
        f"Style: cta,{SANS},{int(48 * s)},&H00FFFFFF,&H00FFFFFF,&H30201A8C,&H00000000,0,0,0,0,100,100,0,0,3,{int(22 * s)},0,2,{int(60 * s)},{int(60 * s)},{int(500 * s)},1",
        f"Style: cbody,{SANS},{int(43 * s)},&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,0,0,0,0,100,100,0,0,1,{int(2 * s)},0,7,{int(56 * s)},{int(56 * s)},{int(220 * s)},1",
    ]
    ev = []
    for i, sc in enumerate(job["scenes"]):
        a, b = starts[i] + 0.15, starts[i] + d[i] - 0.1
        head, *rest = sc["overlay"]
        text = f"{{\\fad(250,200)\\b1\\c&H0000D7FF&}}{_esc(head)}{{\\b0\\c&H00FFFFFF&}}" + "".join(f"\\N{_esc(x)}" for x in rest)
        ev.append(f"Dialogue: 1,{_ts(a)},{_ts(b)},stage,,0,0,0,,{text}")
    c = job["card"]
    a = starts[-1] + 0.1
    ing = "  •  ".join(_esc(x) for x in c["ingredients"])
    steps = "\\N".join(f"{_esc(x)}" for x in c["steps"])
    body = (f"{{\\b1\\c&H0000D7FF&}}{_esc(c.get('ingredients_head', 'উপকরণ'))}{{\\b0\\c&H00FFFFFF&}}\\N{ing}\\N\\N"
            f"{{\\b1\\c&H0000D7FF&}}{_esc(c.get('steps_head', 'প্রণালী'))}{{\\b0\\c&H00FFFFFF&}}\\N{steps}")
    ev.append(f"Dialogue: 2,{_ts(a)},{_ts(end)},ctitle,,0,0,0,,{{\\fad(400,0)}}{_esc(c['title'])}")
    ev.append(f"Dialogue: 2,{_ts(a)},{_ts(end)},cbody,,0,0,0,,{{\\fad(400,0)}}{body}")
    # Owner, 14 Dec 2026: like/share/subscribe on the last recipe page, each with a reason for the viewer; it fades in after the recipe has been seen,
    # in the empty space between the steps and Videosly's captions (80 %), so it never covers the recipe or the captions.
    cta = c.get("cta") or CTA
    lines = "\\N".join(f"{_esc(pre)}{{\\b1\\c&H0000D7FF&}}{_esc(word)}{{\\b0\\c&H00FFFFFF&}}{_esc(post)}" for pre, word, post in cta)
    ev.append(f"Dialogue: 3,{_ts(a + CTA_DELAY)},{_ts(end)},cta,,0,0,0,,{{\\fad(600,0)}}{lines}")
    return "\n".join(["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "", "[V4+ Styles]",
                      "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                      *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *ev]) + "\n"


def build(job: dict, src: str | Path, out: str | Path) -> Path:
    problems = check(job)
    if problems:
        raise ValueError("; ".join(problems))
    w, h = (int(x) for x in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                                       "-of", "csv=p=0", str(src)], text=True).strip().split(",")[:2])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], text=True))
    if abs(dur - sum(job["durations"])) > 2.0:
        raise ValueError(f"the video lasts {dur:.1f} s but the durations add up to {sum(job['durations']):.1f} s: re-read videosly_open_video")
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / "card.ass"
        sub.write_text(ass(job, w, h), encoding="utf-8")
        card_from = sum(job["durations"][:-1])
        vf = (f"tpad=stop_mode=clone:stop_duration={HOLD},"
              f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.72:t=fill:enable='gte(t,{card_from:.2f})',"
              f"ass={sub},format=yuv420p")
        af = f"apad=pad_dur={HOLD},loudnorm=I=-14:TP=-1.5:LRA=11"
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{dur + HOLD:.2f}", str(out)])
    return Path(out)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "build"):
        print(__doc__)
        return 2
    job = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    if argv[0] == "check":
        p = check(job)
        print("\n".join(f"PROBLEM: {x}" for x in p) or "RECIPE CARD OK")
        return 1 if p else 0
    print(build(job, argv[2], argv[3]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
