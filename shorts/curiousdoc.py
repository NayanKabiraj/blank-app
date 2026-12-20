"""CuriousLoop Hindi history documentaries (owner, 20 Dec 2026: a film every second day, shorts/CURIOUSLOOP_HISTORY_DOC.md).

One script.json per film holds the lines, one visual per line and the packaging; this module turns it into the pieces the pipeline needs
(first film: Rome, jobs/curiousloop-doc/2026-12-21-rome). No video is committed (rule 41).

    python -m shorts.curiousdoc build   script.json OUTDIR            ve_1.json, ve_2.json (VideoExpress clips_only jobs, locked camera)
    python -m shorts.curiousdoc compose script.json ids.json OUTDIR   comp1..3.json (Videosly narration compositions; ids = one lib:<id> per line)
    python -m shorts.curiousdoc film    script.json durations.json OUTDIR link1 link2 link3   film.json for shorts/docfilm.py (motion none)
    python -m shorts.curiousdoc thumb   script.json frame.png OUT.jpg        1280x720 Hindi thumbnail

script.json: {"slug", "title", "topic", "lesson", "claims": [{"claim","status","source"}], "sources": [str], "clip_name": "Rome_film_part_{p}_clip{n:02d}_final.mp4",
"job_title": "Rome film part {p}", "packaging": {"title","description","tags"[5-8],"title_card"}, "thumb": {"line1","line2","tag","side"},
"end": {"channel","line","clip_part","clip_n"}, "lines": [{"line": Hindi line 12-34 words, "chapter": str|null, "label": str|null, "shot": "Wide shot", "subject": "of ...", "motion": "..."}]}
Lines are split into two VideoExpress jobs of ceil(n/2) scenes (the end-screen clip is the last scene of job 2) and three Videosly narration videos (each under 300 s).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

STYLE = ("Cinematic 2D stickman animation, simple black stickman figures with round heads, detailed historical backgrounds, dramatic golden light, "
         "atmospheric depth. A recurring guide stickman wears a red cloak and a bronze crested helmet.")
TAG = "ROMAN — a black stickman with a round head wearing a red cloak and a bronze crested helmet"
NEG = "No text, letters or numbers anywhere in the picture. No gore."
PADI = (" The scene is rich with period detail: weathered stone, fine architectural carving, drifting dust and distant figures, historically plausible costumes "
        "and no modern objects, lit with dramatic shadows and a clear single focal point in the centre of the frame.")
LOCK = ("The camera is completely locked off on a fixed tripod, with no zoom, no pan, no tilt and no camera movement at all; only things inside the frame move.")
PADV = (" The picture stays perfectly steady throughout and the figures keep exactly the same simple black stickman design, "
        "with fine environmental movement such as drifting dust and swaying cloth.")
NO_ASIA = (" Every building is clearly of the period and place described, with no anachronistic or wrongly styled architecture.")
B = "https://raw.githubusercontent.com/NayanKabiraj/blank-app/videoexpress-out/"
MUSIC, MUSIC_VOL, VOICE = "turning-point", 0.12, "hin-arjun-male"     # owner picks, 20 Dec 2026


def load(p) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def scene(ln: dict) -> dict:
    img = f"{STYLE} {ln['shot']} {ln['subject']}.{PADI} The recurring guide figure is {TAG}. {NEG}"
    vid = (f"{STYLE} {LOCK} Initially {ln['motion']}. A moment later the light shifts gently across the scene. Then the movement settles into a calm, steady rhythm."
           f"{PADV} The recurring guide figure is {TAG}.")
    sc = {"image_prompt": img, "video_prompt": vid, "seconds": "10", "transition": "time_or_place_jump"}
    if ln.get("chapter"):
        sc["chapter"] = ln["chapter"]
    return sc


def jobs(s: dict) -> list[dict]:
    lines = s["lines"]
    h = math.ceil(len(lines) / 2)
    research = {"lesson": s["lesson"], "claims": s["claims"]}
    end = dict(scene({"shot": "Wide shot", "subject": s["end"]["subject"], "motion": s["end"]["motion"]}))
    out = []
    for p, part in enumerate((lines[:h], lines[h:]), 1):
        sc = [scene(x) for x in part] + ([end] if p == 2 else [])
        out.append({"title": s["job_title"].format(p=p), "kind": "documentary", "channel": "main", "clips_only": True, "outro": False, "ratio": "16:9",
                    "language": "hi", "domain": "History", "topic": s["topic"], "length": len(sc) * 10, "style": STYLE, "ambient": True, "music": False,
                    "research": research, "notes": s.get("notes", "CuriousLoop Hindi history documentary. Locked camera (owner: no zoom or pan)."),
                    "upload": {"title": s["packaging"]["title"][:90], "description": s["packaging"]["description"][:400], "tags": s["packaging"]["tags"]},
                    "scenes": sc})
    return out


def groups(n: int) -> list[tuple[int, int]]:
    a, b = round(n / 3), round(2 * n / 3)
    return [(0, a), (a, b), (b, n)]


def compose(s: dict, ids: list[str]) -> list[dict]:
    assert len(ids) == len(s["lines"]), f"{len(ids)} clip ids for {len(s['lines'])} lines"
    return [{"language": "hi", "segments": [{"narration": s["lines"][i]["line"], "images": [{"media": ids[i], "volume": 0.1}]} for i in range(a, b)]}
            for a, b in groups(len(ids))]


def clip_url(s: dict, i: int) -> str:
    h = math.ceil(len(s["lines"]) / 2)
    return B + (s["clip_name"].format(p=1, n=i + 1) if i < h else s["clip_name"].format(p=2, n=i - h + 1))


def film(s: dict, durations: list[float], links: list[str]) -> dict:
    n = len(s["lines"])
    assert len(durations) == n, f"{len(durations)} durations for {n} lines"
    pk = s["packaging"]
    e = s["end"]
    return {"title": pk["title"], "description": pk["description"], "tags": pk["tags"], "lang": "hi", "privacy": s.get("privacy", "public"),
            "topic": s["topic"], "motion": "none", "narration": links, "durations": durations,
            "beats": [{"clip": clip_url(s, i), "text": x["line"], "chapter": x.get("chapter"), "label": x.get("label")} for i, x in enumerate(s["lines"])],
            "title_card": pk["title_card"], "end": {"clip": B + s["clip_name"].format(p=2, n=e["clip_n"]), "channel": e["channel"], "line": e["line"]},
            "thumbnail": "thumbnail.jpg", "sources": s["sources"]}


def thumb(s: dict, frame: str, out: str) -> None:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont
    ser = "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf"
    san = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
    t = s["thumb"]
    side = t.get("side", "left")
    im = Image.open(frame).convert("RGB").resize((1280, 720))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.1)
    g = Image.new("L", (1280, 720), 0)
    d = ImageDraw.Draw(g)
    for x in range(1280):
        d.line([(x, 0), (x, 720)], fill=int(190 * max(0, 1 - x / 760)) if side == "left" else int(190 * max(0, (x - 520) / 760)))
    im = Image.composite(Image.new("RGB", (1280, 720), (0, 0, 0)), im, g)
    dr = ImageDraw.Draw(im)
    R = ImageFont.Layout.RAQM
    f1, f2, ft = (ImageFont.truetype(ser, 150, layout_engine=R), ImageFont.truetype(ser, 92, layout_engine=R), ImageFont.truetype(san, 52, layout_engine=R))
    x, anc = (50, "la") if side == "left" else (1230, "ra")

    def txt(y, text, f, fill):
        for dx, dy in ((5, 5), (-3, 3), (3, -3)):
            dr.text((x + dx, y + dy), text, font=f, fill=(0, 0, 0), anchor=anc)
        dr.text((x, y), text, font=f, fill=fill, anchor=anc)
    txt(150, t["line1"], f1, (255, 214, 10))
    txt(335, t["line2"], f2, (255, 255, 255))
    w = dr.textlength(t["tag"], font=ft) + 60
    x0 = 50 if side == "left" else 1230 - w
    dr.rounded_rectangle([x0, 500, x0 + w, 590], radius=14, fill=(200, 20, 20))
    dr.text((x0 + 30, 513), t["tag"], font=ft, fill=(255, 255, 255))
    im.save(out, quality=92)


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] not in ("build", "compose", "film", "thumb"):
        print(__doc__)
        return 2
    s = load(argv[1])
    if argv[0] == "build":
        out = Path(argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for i, j in enumerate(jobs(s), 1):
            (out / f"ve_{i}.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"ve_{i}.json: {len(j['scenes'])} scenes")
    elif argv[0] == "compose":
        ids = load(argv[2])
        out = Path(argv[3])
        out.mkdir(parents=True, exist_ok=True)
        for i, c in enumerate(compose(s, ids), 1):
            (out / f"comp{i}.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
            print(f"comp{i}.json: {len(c['segments'])} lines, {sum(len(x['narration'].split()) for x in c['segments'])} words")
    elif argv[0] == "film":
        f = film(s, load(argv[2]), argv[4:7])
        Path(argv[3]).mkdir(parents=True, exist_ok=True)
        (Path(argv[3]) / "film.json").write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"film.json: {len(f['beats'])} lines, {sum(f['durations']):.0f} s of narration")
    else:
        thumb(s, argv[2], argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
