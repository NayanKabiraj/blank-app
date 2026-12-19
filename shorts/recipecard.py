"""Recipe Short finishing for Rupkothar Rannaghor (owner request, 14 Dec 2026): "the video sound is overpowering the narration; show the recipe list at each
stage in the top-left corner; give the full recipe and making process at the end; say at the start to watch till the end for the full recipe".

Videosly assembles the narrated Short (clips nearly muted, no extra sounds); this module then, on the upload runner (upload-url.yml, input recipe_job):
  * draws each stage's ingredient list with quantities in a box in the TOP-LEFT corner (job scenes[i]["overlay"], one line per item);
  * draws the full recipe card (job["card"]: title, servings, ingredients, steps) over the last segment and holds it a few seconds longer;
  * levels the sound so the narration sits on top (loudnorm to -14 LUFS).

    python -m shorts.recipecard check job.json
    python -m shorts.recipecard build job.json in.mp4 out.mp4

FAST FORMAT (owner, 15 Dec 2026; job "format": "fast"; shorts/RUPKOTHA_TASK.md "Fast format"): the Short is 30-45 s of 1-2 s cuts. The job's `segments` (instead of
`scenes`) are the Videosly segments: {narration, cuts: [{clip, start, end}], measure: [{text, at, dur}], overlay?}. `hook` {text} (3-5 words) is drawn big for the first 2 s,
each `measure` text ("১ কাপ / 1 cup") is drawn CENTERED while its step happens, the last segment's narration ends with the closing question, and the recipe card still follows.
    python -m shorts.recipecard compose job.json ids.json     # the videosly_generate_video composition (ids.json: the Videosly media id of each VideoExpress clip, in order)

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
MUSIC_VOLUME = 0.16         # the synthesized tabla under the narration
HOOK_SECONDS = 2.4         # the opening picture (shorts/hookart.py) stays on screen this long
CTA_DELAY = 2.5            # the like/share/subscribe box appears after the viewer has seen the recipe card
CTA = [("রেসিপিটা কাজে লাগলে ", "লাইক", " করুন"),            # (before, action word in gold, after); card["cta"] overrides it
       ("যিনি রাঁধতে ভালোবাসেন, তাঁকে ", "শেয়ার", " করুন"),
       ("রোজ নতুন রান্না পেতে ", "সাবস্ক্রাইব", " করুন")]


def stages(job: dict) -> list[dict]:
    """The Videosly segments: `segments` in the fast format, else the VideoExpress `scenes` (one clip = one segment)."""
    return job.get("segments") or job.get("scenes") or []


def fast_problems(job: dict) -> list[str]:
    """The owner's fast-format rules (15 Dec 2026): 30-45 s, 1-2 s cuts, 3-5 word hook, centered bilingual measures, a closing question, a clean bilingual title."""
    import re
    p = []
    seg, d = job.get("segments") or [], job.get("durations") or []
    if not seg:
        return ["fast format needs `segments`"]
    seen = {}                                     # owner, 19 Dec 2026: no clip is ever replayed in the video
    for i, sg in enumerate(seg, 1):
        ranges = {}
        for c in sg.get("cuts") or []:
            ranges.setdefault(c.get("clip"), []).append((c.get("start", 0), c.get("end", 0)))
            seen.setdefault(c.get("clip"), set()).add(i)
        for clip, rs in ranges.items():
            rs.sort()
            if any(b[0] < a[1] for a, b in zip(rs, rs[1:])):
                p.append(f"segment {i}: the cuts of clip {clip} overlap, so part of it plays twice")
    for clip, segs in seen.items():
        if len(segs) > 1:
            p.append(f"clip {clip} is used in segments {sorted(segs)}: give every segment its own clip, never replay one")
    words = (job.get("hook") or {}).get("text", "").split()
    if not 3 <= len(words) <= 5:
        p.append("hook.text must be 3-5 words (the bold on-screen text of the first 2 seconds)")
    if d and len(d) == len(seg) + 1 and not 30 <= sum(d[:-1]) <= 80:
        p.append(f"the script lasts {sum(d[:-1]):.1f} s; the fast format is 30-80 s: long enough to say every ingredient and step")
    for i, sg in enumerate(seg, 1):
        if not sg.get("narration"):
            p.append(f"segment {i}: no narration")
        for c in sg.get("cuts") or []:
            n = c.get("end", 0) - c.get("start", 0)
            if not 0.8 <= n <= 4.0:
                p.append(f"segment {i}: a cut of {n:.1f} s (cuts are 1-4 s)")
        if not sg.get("cuts"):
            p.append(f"segment {i}: no cuts")
        elif d and len(d) == len(seg) + 1:       # Videosly spreads a segment evenly over its pictures: the real cut length is length / number of cuts
            real = d[i - 1] / len(sg["cuts"])
            if not 1.2 <= real <= 4.0:
                p.append(f"segment {i}: {len(sg['cuts'])} cuts over {d[i - 1]:.1f} s is {real:.1f} s each (cuts are 1.5-4 s: add or remove a cut)")
        for m in sg.get("measure") or []:
            if d and len(d) == len(seg) + 1 and m.get("at", 0.3) + m.get("dur", 1.6) > d[i - 1] + 0.05:
                p.append(f"segment {i}: measure '{m.get('text', '')}' runs past the end of its {d[i - 1]:.1f} s segment")
    meas = [m for sg in seg for m in sg.get("measure") or []]
    need = 1 if job.get("short") == "hacks" else 3          # a hack Short ("short": "hacks") has fewer quantities than a recipe
    if len(meas) < need:
        p.append(f"at least {need} on-screen measures (each as 'বাংলা / English', for example '১ কাপ / 1 cup')")
    for m in meas:
        t = m.get("text", "")
        if "/" not in t or not re.search(r"[0-9\u09e6-\u09ef\u00bc\u00bd\u00be]", t) or not re.search(r"[A-Za-z]", t):
            p.append(f"measure '{t}' must be Bengali / English with the number, like '১ কাপ / 1 cup'")
    first = seg[0].get("narration", "")
    if re.match(r"\s*(আজ|আজকে|আসুন|আমরা|নমস্কার|হ্যালো|স্বাগতম)", first):
        p.append("the first segment must open with the promise or the finished dish, not 'Today we make...' or a greeting (YouTube Studio advice, 16 Dec 2026)")
    if "!" not in first and "?" not in first:
        p.append("the first segment must open with a promise or a problem that ends in ! or ? (for example 'নরম পাটিসাপটা, ঠিক মাপে!')")
    if "?" not in seg[-1].get("narration", "") and "\u061f" not in seg[-1].get("narration", ""):
        p.append("the last segment's narration must end with a short question for the viewers")
    up = job.get("upload") or {}
    t = up.get("title", "")
    if "#" in t:
        p.append("the title must have no hashtags (they go in the description)")
    if t and not (re.search(r"[\u0980-\u09ff]", t) and re.search(r"[A-Za-z]", t)):
        p.append("the title must be bilingual: Bengali + English")
    if len(re.findall(r"#\w+", up.get("description", ""))) < 3:
        p.append("the description must carry the hashtags (at least 3)")
    return p


def compose(job: dict, ids: list) -> dict:
    """The videosly_generate_video composition of a fast job: every segment's cuts are slices of the VideoExpress clips (media ids in clip order), clips muted (volume 0)."""
    segs = []
    for i, sg in enumerate(stages(job), 1):
        imgs = [{"media": ids[c["clip"] - 1], "start": c["start"], "end": c["end"], "volume": 0} for c in sg["cuts"]]
        segs.append({"passage": i, "narration": sg["narration"], "images": imgs})
    segs.append({"passage": len(segs) + 1, "narration": job["end_narration"], "images": []})
    return {"language": "bn", "segments": segs}


def check(job: dict) -> list[str]:
    p = []
    fast = job.get("format") == "fast"
    sc, card, d = stages(job), job.get("card") or {}, job.get("durations") or []
    if not sc:
        p.append("no scenes")
    for i, s in enumerate(sc):
        if not s.get("overlay"):
            if not fast:
                p.append(f"scene {i + 1}: no overlay lines (the top-left stage list)")
        elif len(s["overlay"]) > 7:
            p.append(f"scene {i + 1}: {len(s['overlay'])} overlay lines, at most 7 fit")
    if fast:
        p += fast_problems(job)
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
        f"Style: hook,{SERIF},{int(96 * s)},&H0000D7FF,&H00FFFFFF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,{int(6 * s)},0,8,{int(50 * s)},{int(50 * s)},{int(330 * s)},1",
        f"Style: measure,{SANS},{int(78 * s)},&H00FFFFFF,&H00FFFFFF,&H70000000,&H00000000,1,0,0,0,100,100,0,0,3,{int(16 * s)},0,5,{int(50 * s)},{int(50 * s)},{int(0 * s)},1",
        f"Style: cbody,{SANS},{int(43 * s)},&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,0,0,0,0,100,100,0,0,1,{int(2 * s)},0,7,{int(56 * s)},{int(56 * s)},{int(220 * s)},1",
    ]
    ev = []
    for i, sc in enumerate(stages(job)):
        a, b = starts[i] + 0.15, starts[i] + d[i] - 0.1
        if sc.get("overlay"):
            head, *rest = sc["overlay"]
            text = f"{{\\fad(250,200)\\b1\\c&H0000D7FF&}}{_esc(head)}{{\\b0\\c&H00FFFFFF&}}" + "".join(f"\\N{_esc(x)}" for x in rest)
            ev.append(f"Dialogue: 1,{_ts(a)},{_ts(b)},stage,,0,0,0,,{text}")
        for m in sc.get("measure") or []:          # centered quantity, on screen while its step happens
            ma = starts[i] + m.get("at", 0.3)
            ev.append(f"Dialogue: 4,{_ts(ma)},{_ts(min(ma + m.get('dur', 1.6), starts[i] + d[i]))},measure,,0,0,0,,{{\\fad(120,120)}}{_esc(m['text'])}")
    if (job.get("hook") or {}).get("text") and (job["hook"].get("art") is False):         # plain text hook; by default the hook is the picture of shorts/hookart.py
        ev.append(f"Dialogue: 5,{_ts(0.0)},{_ts(2.0)},hook,,0,0,0,,{{\\fad(0,200)}}{_esc(job['hook']['text'])}")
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
              f"ass={sub}")
        hook = job.get("hook") or {}
        music = job.get("bed") or (job.get("music") if isinstance(job.get("music"), dict) else {})          # `bed`: the VideoExpress validator wants `music` false or a mood word
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src)]
        vchain = f"[0:v]{vf}[v0]"
        vout = "[v0]"
        nxt = 1
        if hook.get("text") and hook.get("art") is not False:       # the scroll-stopping opening picture, on from the very first frame
            from . import hookart
            png = hookart.render(hook["text"], Path(tmp) / "hook.png", hook.get("label", "সেরা স্বাদে"), hook.get("banner"))
            hs = float(hook.get("seconds", HOOK_SECONDS))
            cmd += ["-loop", "1", "-t", f"{hs + 1:.2f}", "-i", str(png)]
            vchain += f";[{nxt}:v]format=rgba,fade=t=out:st={hs - 0.3:.2f}:d=0.3:alpha=1[h];[v0][h]overlay=0:0:enable='lt(t,{hs:.2f})'[v1]"
            vout = "[v1]"
            nxt += 1
        vchain += f";{vout}format=yuv420p[v]"
        if music.get("track") in ("tabla", "bengali"):             # a synthesized bed under the narration (shorts/tabla.py), levelled together with it
            from . import tabla
            if music["track"] == "bengali":                         # tanpura drone + bansuri (raga Khamaj) + soft kaharwa
                wav = tabla.make_bengali(Path(tmp) / "bed.wav", dur + HOLD + 1)
            else:
                wav = tabla.make(Path(tmp) / "bed.wav", dur + HOLD + 1, float(music.get("bpm", 104)))
            cmd += ["-i", str(wav)]
            achain = (f"[0:a]apad=pad_dur={HOLD}[n];[{nxt}:a]lowpass=f=6500,volume={music.get('volume', MUSIC_VOLUME)}[m];"
                      f"[n][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        else:
            achain = f"[0:a]apad=pad_dur={HOLD},loudnorm=I=-14:TP=-1.5:LRA=11[a]"
        subprocess.check_call(cmd + ["-filter_complex", f"{vchain};{achain}", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                                     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{dur + HOLD:.2f}", str(out)])
    return Path(out)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "build", "compose"):
        print(__doc__)
        return 2
    job = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    if argv[0] == "check":
        p = check(job)
        print("\n".join(f"PROBLEM: {x}" for x in p) or "RECIPE CARD OK")
        return 1 if p else 0
    if argv[0] == "compose":
        print(json.dumps(compose(job, json.loads(Path(argv[2]).read_text(encoding="utf-8"))), ensure_ascii=False))
        return 0
    print(build(job, argv[2], argv[3]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
