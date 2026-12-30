"""CuriousLoop Hindi history documentaries (owner, 20 Dec 2026: a film every day, shorts/CURIOUSLOOP_HISTORY_DOC.md).

One script.json per film holds the lines, one visual per line and the packaging; this module turns it into the pieces the pipeline needs
(first film: Rome, jobs/curiousloop-doc/2026-12-21-rome). No video is committed (rule 41).

    python -m shorts.curiousdoc check   script.json                    advisory: shot variety and the war/map/artifact mix
    python -m shorts.curiousdoc research script.json OUTDIR            research/sources.md, chronology.md, fact_check.md, historical_uncertainties.md
    python -m shorts.curiousdoc build   script.json OUTDIR            ve_1.json, ve_2.json (VideoExpress clips_only jobs, locked camera)
    python -m shorts.curiousdoc compose script.json ids.json OUTDIR   comp1..3.json (Videosly narration compositions; ids = one lib:<id> per line)
    python -m shorts.curiousdoc film    script.json durations.json OUTDIR link1 link2 link3   film.json for shorts/docfilm.py (motion none)
    python -m shorts.curiousdoc poster  script.json hero.png animal.png OUT.jpg   wildlife poster thumbnail (script `poster` block)
    python -m shorts.curiousdoc thumb   script.json frame.png OUT.jpg        1280x720 Hindi thumbnail

script.json: {"slug", "title", "topic", "lesson", "claims": [{"claim","status","source"}], "sources": [str], "clip_name": "Rome_film_part_{p}_clip{n:02d}_final.mp4",
"job_title": "Rome film part {p}", "packaging": {"title","description","tags"[5-8],"title_card"}, "thumb": {"line1","line2","tag","side"},
"end": {"channel","line","clip_part","clip_n"}, "lines": [{"line": Hindi line 12-34 words, "chapter": str|null, "label": str|null, "kind": one of KINDS (optional), "shot": "Wide shot" (optional with a kind),
"subject": "of ..." (no kind) or the specifics of the kind's scene, "motion": "..." (optional with a kind)}]}
Scene cards (owner, 22 Dec 2026; optional, for films with people AND animals in one frame): script-level "cast": {key: tag of at most 40 words, e.g. CORBETT, TIGRESS, TRACKER, ELDER},
and per line "cast": [keys] (at most 3), "layout" (who stands where in the frame), "light", "palette", "motion", "shot", "subject". The tags are pasted word for word into every scene
that names them, so interacting characters share ONE frame and look the same in every scene; `check` flags a missing field, an unknown key or a repeated light+palette+shot.
Scene kinds: war, siege, map, city, court, portrait, artifact, sea, march (see KINDS). Maps are drawn WITHOUT writing; place names go in the line's `label` (added in the cut).
Lines are split into two VideoExpress jobs of ceil(n/2) scenes (the end-screen clip is the last scene of job 2) and three to five Videosly narration videos (each under 300 s).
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
MUSIC, MUSIC_VOL, VOICE = "quiet-dawn", 0.06, "hin-arjun-male"     # Arjun again from 22 Dec 2026 (owner); Vikram Khanna was used 21-22 Dec; owner picks, 20 Dec 2026 (Turning Point at 0.12 overwhelmed the voice)


# Scene kinds (owner, 20 Dec 2026: "more detailed war scenes, world maps and the other things a documentary needs"). A line may carry "kind"; its
# `subject` then names the specific content and the kind adds the documentary look. Bloodless (rule: no gore): the dead are shown only as dropped shields.
KINDS = {
    "war": {"shot": "Wide shot", "look": "a vast battlefield with fine period detail seen from a hill, thousands of tiny stickman soldiers in two opposing colour-coded armies in tight formations, "
            "rows of raised spears and shields, cavalry charging in long lines, standard-bearers with banners, drifting dust and smoke, a dramatic sky; no blood and no gore, the fallen are shown only as dropped shields and spears",
            "motion": "the two armies advance in tight formation, the banners wave, the cavalry lines gallop across the field and dust rolls over the ground"},
    "siege": {"shot": "Low-angle shot", "look": "a detailed siege of a great walled city, tall stone walls and towers, stickman defenders along the battlements, stickman attackers with long ladders, "
              "a siege tower, catapults and battering rams, flaming arrows crossing the sky, smoke rising; no blood and no gore",
              "motion": "the siege tower rolls forward, the catapults swing, flaming arrows cross the sky and smoke rises from the walls"},
    "map": {"shot": "High-angle shot", "look": "a top-down view of a large aged parchment map with painted coastlines, rivers, mountain ranges and seas in rich colours, territories shaded in solid colour blocks, "
            "tiny stickman armies and small ships travelling along glowing dotted routes; absolutely no writing, no letters, no numbers and no labels on the map",
            "motion": "the shaded territory slowly spreads across the map, tiny armies and ships travel along the glowing dotted routes and a soft light sweeps over the parchment"},
    "city": {"shot": "Wide shot", "look": "a grand panoramic view of a historic city with monumental buildings, streets, markets, walls and a river or harbour, crowded with tiny stickman citizens",
             "motion": "the tiny stickman citizens walk through the streets, smoke rises from chimneys and boats move on the water"},
    "court": {"shot": "Medium shot", "look": "a grand royal hall or council chamber with tall columns, banners and rich fabrics, stickman rulers, advisers and guards in period dress",
              "motion": "the stickman advisers lean toward the ruler, a guard shifts his stance and torch flames flicker across the walls"},
    "portrait": {"shot": "Close-up", "look": "a dramatic close-up portrait of one important stickman in detailed period costume and distinctive accessories against a historic backdrop",
                 "motion": "the cloak and plume sway in the wind and the light moves slowly across the costume"},
    "artifact": {"shot": "Extreme close-up", "look": "an extreme close-up of a historic object, such as ancient coins, a sword, a helmet, a carved stone, a clay tablet or a scroll, on a textured surface in raking light; no writing or letters on it",
                 "motion": "dust motes drift through the beam of light and a small flame flickers beside the object"},
    "sea": {"shot": "Wide shot", "look": "a detailed seascape or harbour with historic wooden ships, billowing sails and oars, stickman sailors, and a busy quay with cargo",
            "motion": "the ships glide over the waves, the sails fill with wind and stickman sailors move along the decks"},
    "march": {"shot": "Wide shot", "look": "a long column of tiny stickman travellers, soldiers or caravans winding through a dramatic landscape of mountains, desert or forest",
              "motion": "the long column moves steadily along the road, dust rises and the clouds drift"},
}
# The wildlife series "Shadows of the Jungle" (owner, 20 Dec 2026; posted on the same channel, 8-10 min, music kept, uploads PRIVATE until reviewed):
# photorealistic documentary look, one fixed tigress identity (a labelled reconstruction), no stickmen.
JUNGLE_STYLE = ("Photorealistic cinematic wildlife documentary footage shot on a cinema camera, natural light, atmospheric depth, realistic anatomy and textures, "
                "authentic Kumaon Himalayan foothills and sal forest.")
# Visual style switch (owner, 26 Dec 2026): every Shadows of the Jungle film is PHOTOREAL by default; set `"visual_style": "graphic_novel"` in script.json to draw the
# same film as a semi-realistic graphic-novel illustration (sample approved 26 Dec 2026). Prompts, cast tags, strict rules and the music bed stay the same.
GRAPHIC_NOVEL_STYLE = ("Semi-realistic cinematic graphic-novel illustration, detailed digital painting with fine ink outlines, muted earthy palette of forest green, "
                       "ochre, sepia and tiger orange, Kumaon sal forest.")
VISUAL_STYLES = {"photoreal": JUNGLE_STYLE, "graphic_novel": GRAPHIC_NOVEL_STYLE}
# Music bed (owner, 26 Dec 2026): the owner's own track "Shadow of Kumaon", mixed under the narration by docfilm at a low level; "none" in script.json switches it off.
MUSIC_BEDS = {"shadow_of_kumaon": {"file": "assets/music/shadow-of-kumaon.mp3", "volume": 0.14, "fade_in": 3, "fade_out": 4}}


def visual_style(s: dict) -> str:
    """The style sentence for a script: the series default, or for the jungle series the script's `visual_style` (photoreal unless it says otherwise)."""
    if s.get("series") == "jungle":
        return VISUAL_STYLES[s.get("visual_style", "photoreal")]
    return SERIES[s.get("series", "history")]["style"]


JUNGLE_TIGER = ("The tiger is an adult female Bengal tigress with a pale orange coat, narrow dense black stripes and a slightly scarred right muzzle "
                "(a cinematic reconstruction, not documented).")
JUNGLE_LEOPARD = ("The leopard is an adult male Indian leopard with a golden-tan coat, dark rosettes and a broad head, a little over two metres long "
                  "(a cinematic reconstruction, not documented).")
JUNGLE_NEG = "No text, letters, numbers or watermark anywhere in the picture. No blood and no gore. No modern objects."
JUNGLE_KINDS = {
    "forest": {"shot": "Wide shot", "look": "a dense sal forest in the Kumaon foothills with tall dark trunks, mist and shafts of light",
               "motion": "the mist drifts slowly between the trunks and leaves sway in the breeze"},
    "tiger": {"shot": "Medium shot", "look": "an adult tigress moving through the forest", "motion": "the tigress moves steadily and the leaves and mist move around her", "tiger": True},
    "tiger-close": {"shot": "Close-up", "look": "the face of the tigress in natural light", "motion": "the tigress blinks slowly and her whiskers and fur stir slightly", "tiger": True},
    "leopard": {"shot": "Medium shot", "look": "an adult male leopard moving along a hillside path at dusk", "motion": "the leopard pads steadily and grass and mist move around him", "tiger": True, "leopard": True},
    "leopard-close": {"shot": "Close-up", "look": "the face of the leopard in dim natural light", "motion": "the leopard blinks slowly and his whiskers and fur stir slightly", "tiger": True, "leopard": True},
    "village": {"shot": "Wide shot", "look": "a hill village of the early 1900s with stone houses, slate roofs, terraced fields and villagers in simple traditional clothes seen from far away",
                "motion": "villagers walk along the paths and wood smoke rises from the houses"},
    "hunter": {"shot": "Over-the-shoulder shot", "look": "a man in 1900s khaki bush clothes and a wide-brimmed hat holding an old double-barrelled rifle, seen only from behind or in silhouette so no face is visible",
               "motion": "mist drifts through the forest in front of him and he slowly turns his head"},
    "river": {"shot": "High-angle shot", "look": "a forested river valley with a wide shingle river, steep slopes and drifting mist", "motion": "the mist drifts along the valley and the river glitters"},
    "night": {"shot": "Wide shot", "look": "a dark forest at night under moonlight and mist with distant warm lantern lights", "motion": "fireflies glow and the mist drifts through the moonlight"},
    "track": {"shot": "Extreme close-up", "look": "tiger tracks or a paw print pressed in wet forest mud", "motion": "water seeps slowly into the print and a leaf trembles"},
    "artifact": {"shot": "Close-up", "look": "an old leather-bound book, a brass compass and an oil lantern on a rough wooden table in warm light", "motion": "the lantern flame flickers and dust drifts through the light"},
}
SERIES = {
    "history": {"style": STYLE, "kinds": KINDS, "neg": NEG, "domain": "History", "tag": TAG},
    "jungle": {"style": JUNGLE_STYLE, "kinds": JUNGLE_KINDS, "neg": JUNGLE_NEG, "domain": "History", "tag": None},
}
KIND_QUOTAS = {"war+siege": 6, "map": 5}          # advisory minimums per film for a war or empire topic; lighter topics may use fewer


def load(p) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def scene_card(ln: dict, cast: dict, style: str, neg: str) -> dict:
    """A scene card (owner, 22 Dec 2026): a fixed cast bible (`cast` {key: short identity tag}) pasted word for word into every
    scene that names those keys in `ln["cast"]`, and the layout of the frame, light and palette written out, so characters that
    belong together (Corbett and the tigress) share one frame and look the same in every scene."""
    tags = " ".join(cast[k] for k in ln["cast"])
    img = (f"{style} {ln.get('shot', 'Wide shot')} {ln['subject']}. {tags} Layout: {ln['layout']} Light: {ln['light']} "
           f"Palette: {ln['palette']}. Layered depth: foreground, middle, far background. {neg}")
    if len(img.split()) < 125:       # the validator wants 120-220 words: a plain, accurate padding sentence for sparse scenes
        img = img.replace(" Layered depth:", " The scene has period and place accuracy, fine natural detail, realistic proportions and a clear focal point. Layered depth:")
    vid = f"{style} {LOCK} {tags} {ln['motion']} The picture stays steady throughout."
    sc = {"image_prompt": img, "video_prompt": vid, "seconds": "10", "transition": "time_or_place_jump"}
    if ln.get("chapter"):
        sc["chapter"] = ln["chapter"]
    return sc


def scene(ln: dict, series: str = "history", cast: dict | None = None, style: str | None = None) -> dict:
    cfg = SERIES[series]
    style, neg = style or cfg["style"], cfg["neg"]
    if ln.get("cast") is not None and ln.get("layout"):
        return scene_card(ln, cast or {}, style, neg)
    k = cfg["kinds"].get(ln.get("kind", ""))
    if series == "jungle":
        tiger = (" " + (JUNGLE_LEOPARD if (ln.get("animal") == "leopard" or (k or {}).get("leopard")) else JUNGLE_TIGER)) if (ln.get("tiger") or (k or {}).get("tiger")) else ""
        shot = ln.get("shot") or (k or {}).get("shot", "Wide shot")
        look = f"{k['look']}: " if k else ""
        pad = " The scene has period and place accuracy, fine natural detail, realistic proportions and a clear focal point. The light is natural and moody with soft contrast, an earthy palette of greens, ambers and deep shadows, and layered depth from foreground to far background."
        img = f"{style} {shot} of {look}{ln['subject']}.{pad}{tiger} {neg}"
        mot = ln.get("motion") or (k or {}).get("motion", "natural movement stirs the scene")
        vid = (f"{style} {LOCK} Initially {mot}. A moment later the light shifts gently across the scene. Then the movement settles into a calm, steady rhythm."
               f" The picture stays perfectly steady throughout, with fine environmental movement such as drifting dust and swaying cloth.{tiger}")
    else:
        if k:      # documentary look from the kind, the specifics from `subject` and `motion`
            shot = ln.get("shot") or k["shot"]
            pad = (" Richly detailed, historically accurate architecture, costumes, weapons and geography with no modern objects, dramatic shadows and a clear focal point.")
            img = f"{style} {shot} of {k['look']}: {ln['subject']}.{pad} The recurring guide figure is {TAG}. {neg}"
            mot = ln.get("motion") or k["motion"]
        else:
            img = f"{style} {ln['shot']} {ln['subject']}.{PADI} The recurring guide figure is {TAG}. {neg}"
            mot = ln["motion"]
        vid = (f"{style} {LOCK} Initially {mot}. A moment later the light shifts gently across the scene. Then the movement settles into a calm, steady rhythm."
               f"{PADV} The recurring guide figure is {TAG}.")
    sc = {"image_prompt": img, "video_prompt": vid, "seconds": "10", "transition": "time_or_place_jump"}
    if ln.get("chapter"):
        sc["chapter"] = ln["chapter"]
    return sc


CLIPS_PER_JOB = 16
WORDS_PER_SECOND = 2.9      # Videosly narration pace (measured with Arjun on 23 Dec 2026: about 7 s per 20 words)


def line_seconds(ln: dict) -> float:
    return len(ln["line"].split()) / WORDS_PER_SECOND


def line_scenes(ln: dict) -> list[dict]:
    """The pictures of one narration line: the line itself plus its `extra` scenes (owner, 23 Dec 2026): a long sentence gets
    several clips so no clip freezes while the narrator is still speaking. Each extra scene inherits the line's fields."""
    base = {k: v for k, v in ln.items() if k not in ("extra", "line", "label")}
    return [ln] + [{**base, **e} for e in ln.get("extra", [])]


def flat_scenes(s: dict) -> list[dict]:
    return [x for ln in s["lines"] for x in line_scenes(ln)]


def parts_of(s: dict) -> list[tuple[int, int]]:
    """(start, end) of each VideoExpress job over the flat scene list. Old scripts (no extras): two halves; with extras: balanced jobs of at most CLIPS_PER_JOB clips."""
    n = len(flat_scenes(s))
    k = 2 if n == len(s["lines"]) else max(2, math.ceil((n + 1) / CLIPS_PER_JOB))       # + the end clip, which goes into the last job
    if n == len(s["lines"]):
        h = math.ceil(n / k)
        return [(i, min(i + h, n)) for i in range(0, n, h)]
    q, r = divmod(n, k)
    out, i = [], 0
    for j in range(k):
        m = q + (1 if j < r else 0)
        out.append((i, i + m))
        i += m
    return out


def last_chapter(s: dict, k: int) -> str | None:
    """The chapter title in force at flat scene k."""
    pos, cur = 0, None
    for ln in s["lines"]:
        if ln.get("chapter"):
            cur = ln["chapter"]
        pos += len(line_scenes(ln))
        if pos > k:
            return cur
    return cur


def jobs(s: dict) -> list[dict]:
    series = s.get("series", "history")
    cfg = SERIES[series]
    rc = s.get("research", {}).get("claims")
    research = {"lesson": s["lesson"], "claims": ([{"claim": c["text"], "status": c["status"], "source": ", ".join(c["sources"])} for c in rc] if rc else s["claims"])}
    style = visual_style(s)
    end = dict(scene({"shot": "Wide shot", "subject": s["end"]["subject"], "motion": s["end"]["motion"]}, series, None, style))
    flat = flat_scenes(s)
    spans = parts_of(s)
    out = []
    for p, (x0, x1) in enumerate(spans, 1):
        sc = [scene(x, series, s.get("cast"), style) for x in flat[x0:x1]] + ([end] if p == len(spans) else [])
        if not any(x.get("chapter") for x in sc):      # the validator wants a chapter on every job's first scene: the one in force
            sc[0]["chapter"] = last_chapter(s, x0) or "1"
        out.append({"title": s["job_title"].format(p=p), "kind": "documentary", "channel": "main", "clips_only": True, "outro": False, "ratio": "16:9",
                    "language": "hi", "domain": cfg["domain"], "topic": s["topic"], "length": len(sc) * 10, "style": style, "ambient": True, "music": False,
                    "research": research, "notes": s.get("notes", "CuriousLoop Hindi history documentary. Locked camera (owner: no zoom or pan)."),
                    "upload": {"title": s["packaging"]["title"][:90], "description": s["packaging"]["description"][:400], "tags": s["packaging"]["tags"]},
                    "scenes": sc})
    return out


def groups(n: int) -> list[tuple[int, int]]:
    """Narration videos: three for up to 45 lines, one more for every further 15 lines (10-15 minute films, owner 27 Dec 2026), each under 300 s."""
    k = max(3, math.ceil(n / 15))
    cuts = [round(i * n / k) for i in range(k + 1)]
    return [(cuts[i], cuts[i + 1]) for i in range(k)]


JUNGLE_LOOK = {"voice": "hin-arjun-male", "captions": {"preset": "none"}, "music": {"track": "none"}, "motion": "still", "soundEffects": False}   # videosly_generate_video `look` for every Shadows of the Jungle narration (owner, 24 Dec 2026)   # Arjun again from 30 Dec 2026 (owner); Sanjay Patel and Vikram Khanna before


def compose(s: dict, ids: list[str]) -> list[dict]:
    """ids: one lib:<id> per scene in flat order (a line with extras takes several; Videosly spreads a segment's pictures over its narration)."""
    n_scenes = len(flat_scenes(s))
    assert len(ids) == n_scenes, f"{len(ids)} clip ids for {n_scenes} scenes"
    vol = 0.05 if s.get("series") == "jungle" else 0.1
    pos, segs = 0, []
    for ln in s["lines"]:
        m = len(line_scenes(ln))
        x = {"narration": ln["line"], "images": [{"media": ids[pos + j], "volume": vol} for j in range(m)]}
        pos += m
        if ln.get("sound"):                     # a looping ambience at a low explicit volume (rule 47 style: narration must stay audible)
            x["sounds"] = [{"sound": ln["sound"], "volume": 0.06 if s.get("series") == "jungle" else 0.08}]
            if s.get("series") == "jungle":     # owner, 24 Dec 2026: no music, only a low creeping jungle ambience: the line's ambience plus a dark low drone
                x["sounds"].append({"sound": "low-drone", "volume": 0.03})
        segs.append(x)
    return [{"language": "hi", "segments": segs[a:b]} for a, b in groups(len(segs))]


def clip_url(s: dict, k: int) -> str:
    """URL of flat scene k (0-based) on videoexpress-out."""
    for p, (x0, x1) in enumerate(parts_of(s), 1):
        if x0 <= k < x1:
            return B + s["clip_name"].format(p=p, n=k - x0 + 1)
    raise IndexError(k)


def film(s: dict, durations: list[float], links: list[str]) -> dict:
    """durations: seconds per narration LINE. A line with extra scenes becomes several beats (the line's seconds split evenly); film.json
    `durations` is per beat, `line_beats` says how many beats each line has (echoshort and the narration parts work on lines)."""
    n = len(s["lines"])
    assert len(durations) == n, f"{len(durations)} durations for {n} lines"
    pk = s["packaging"]
    e = s["end"]
    beats, bd, lb, k = [], [], [], 0
    for ln, d in zip(s["lines"], durations):
        m = len(line_scenes(ln))
        lb.append(m)
        for j in range(m):
            beats.append({"clip": clip_url(s, k), "text": ln["line"], "chapter": ln.get("chapter") if j == 0 else None, "label": ln.get("label") if j == 0 else None})
            bd.append(round(d / m, 3))
            k += 1
    spans = parts_of(s)
    f = {"title": pk["title"], "description": pk["description"], "tags": pk["tags"], "lang": "hi", "privacy": s.get("privacy", "public"),
         "topic": s["topic"], "motion": "none", "narration": links, "durations": bd,
         "beats": beats,
         "title_card": pk["title_card"], "end": {"clip": B + s["clip_name"].format(p=len(spans), n=spans[-1][1] - spans[-1][0] + 1), "channel": e["channel"], "line": e["line"]},
         "thumbnail": "thumbnail.jpg", "sources": s.get("sources") or [f"{x['title']} ({x['publisher']})" for x in s["research"]["sources"] if x.get("opened")]}
    if any(m > 1 for m in lb):
        f["line_beats"] = lb
    bed = s.get("music", "shadow_of_kumaon" if s.get("series") == "jungle" else "none")
    if bed != "none":
        f["music"] = dict(MUSIC_BEDS[bed])
    return f


def thumb(s: dict, frame: str, out: str) -> None:
    """Reference style (owner, 23 Dec 2026): the animal on the right, never under the text; a big yellow Hindi title (stroke), a white second word, a red tag.
    script `thumb`: line1, line2, tag, optional shift (px the frame moves right, default 330) and flip (true mirrors the frame so the animal sits on the right)."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
    ser = "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf"
    san = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
    t = s["thumb"]
    R = ImageFont.Layout.RAQM
    im = Image.open(frame).convert("RGB").resize((1280, 720))
    if t.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.2)).enhance(1.15)
    can = im.crop((0, 0, 40, 720)).resize((1280, 720)).filter(ImageFilter.GaussianBlur(30))
    can.paste(im, (int(t.get("shift", 330)), 0))
    g = Image.new("L", (1280, 720), 0)
    gd = ImageDraw.Draw(g)
    for x in range(1280):
        gd.line([(x, 0), (x, 720)], fill=int(215 * max(0, 1 - x / 640)))
    can = Image.composite(Image.new("RGB", (1280, 720), (0, 0, 0)), can, g)
    dr = ImageDraw.Draw(can)
    f1, f2, ft = (ImageFont.truetype(ser, 170, layout_engine=R), ImageFont.truetype(ser, 150, layout_engine=R), ImageFont.truetype(san, 58, layout_engine=R))
    dr.text((36, 40), t["line1"], font=f1, fill=(255, 221, 0), stroke_width=9, stroke_fill=(0, 0, 0))
    dr.text((36, 235), t["line2"], font=f2, fill=(255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
    w = dr.textlength(t["tag"], font=ft) + 56
    dr.rounded_rectangle([36, 440, 36 + w, 530], radius=16, fill=(215, 20, 20), outline=(255, 255, 255), width=4)
    dr.text((64, 450), t["tag"], font=ft, fill=(255, 255, 255))
    if t.get("chip"):                                     # place, year and the person: more to read at a glance
        fc = ImageFont.truetype(san, 44, layout_engine=R)
        cw = dr.textlength(t["chip"], font=fc) + 44
        dr.rounded_rectangle([36, 560, 36 + cw, 632], radius=12, fill=(0, 0, 0), outline=(255, 221, 0), width=3)
        dr.text((58, 566), t["chip"], font=fc, fill=(255, 221, 0))
    can.save(out, quality=93)


def poster(s: dict, hero: str, animal: str, out: str) -> None:
    """Poster thumbnail (owner, 22 Dec 2026, wildlife films): the man large on the left, the animal's face top-centre, huge white title
    with a black outline, a red banner with a yellow number, a yellow paper tag and a parchment place-and-year tag. English text.
    s["poster"] = {"title1","title2","num","banner","tag","place"}; every claim on it must be true (use OFFICIAL / DISPUTED where needed)."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
    P = s["poster"]
    W, H = 1280, 720
    black = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
    bold = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
    ser = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    a = Image.open(animal).convert("RGB")
    bg = ImageEnhance.Brightness(a.resize((W, H)).filter(ImageFilter.GaussianBlur(14))).enhance(0.6)
    # animal face, top centre, feathered
    ah = 430
    aw = int(a.width * ah / a.height)
    an = a.resize((aw, ah))
    an = an.crop((max(0, aw // 2 - 360), 0, min(aw, aw // 2 + 360), ah))
    m = Image.new("L", an.size, 0)
    ImageDraw.Draw(m).ellipse((10, 6, an.width - 10, an.height - 6), fill=255)
    bg.paste(an, (520, -40), m.filter(ImageFilter.GaussianBlur(22)))
    # the man, left, feathered towards the right
    h = Image.open(hero).convert("RGB")
    hh = 900
    hw = int(h.width * hh / h.height)
    cx = int(hw * P.get("hero_x", 0.5))
    cx = min(max(cx, 330), hw - 330)
    hr = h.resize((hw, hh)).crop((cx - 330, 60, cx + 330, 780))
    hm = Image.new("L", hr.size, 255)
    d = ImageDraw.Draw(hm)
    for x in range(hr.width):
        d.line([(x, 0), (x, hr.height)], fill=int(255 * min(1, max(0, (hr.width - x) / 240))))
    bg.paste(ImageEnhance.Contrast(hr).enhance(1.15), (0, 0), hm)
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    for y in range(H):
        dv.line([(0, y), (W, y)], fill=int(120 * max(0, (y - 420) / 300)))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, vig)
    dr = ImageDraw.Draw(im)

    def stroke(xy, text, font, fill, anchor="la", sw=8):
        dr.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
    def fit(text, size):
        f = ImageFont.truetype(black, size)
        while dr.textlength(text, font=f) > 800:
            size -= 4
            f = ImageFont.truetype(black, size)
        return f
    u = 40 if P.get("hindi") else 0     # with a Hindi line everything above it moves up
    stroke((830, 190 - u), P["title1"], fit(P["title1"], 84), (255, 215, 0), "ma", 7)
    stroke((830, 262 - u), P["title2"], fit(P["title2"], 112), (255, 255, 255), "ma", 8)
    # red banner with the yellow number
    dr.polygon([(330, 392 - u), (1260, 380 - u), (1250, 482 - u), (322, 494 - u)], fill=(190, 15, 15), outline=(255, 255, 255))
    fn, fb = ImageFont.truetype(black, 88), ImageFont.truetype(black, 70)
    nw = dr.textlength(P["num"] + " ", font=fn) if P.get("num") else 0
    bw = dr.textlength(P["banner"], font=fb)
    x0 = 790 - (nw + bw) / 2
    if P.get("num"):
        stroke((x0, 438 - u), P["num"] + " ", fn, (255, 215, 0), "lm", 6)
    stroke((x0 + nw, 438 - u), P["banner"], fb, (255, 255, 255), "lm", 6)
    # yellow paper tag
    ft = ImageFont.truetype(black, 50)
    tw = dr.textlength(P["tag"], font=ft) + 60
    tx = 790 - tw / 2
    dr.polygon([(tx, 506 - u), (tx + tw, 500 - u), (tx + tw - 10, 582 - u), (tx + 8, 588 - u)], fill=(255, 205, 20))
    dr.text((790, 544 - u), P["tag"], font=ft, fill=(20, 15, 5), anchor="mm")
    # parchment place tag
    fp = ImageFont.truetype(ser, 38)
    pw = dr.textlength(P["place"], font=fp) + 70
    px = 790 - pw / 2
    dr.rectangle((px, 617 + (28 if u else 0), px + pw, 683 + (14 if u else 0)), fill=(232, 205, 150), outline=(90, 60, 25), width=3)
    dr.text((790, 650 + (21 if u else 0)), P["place"], font=fp, fill=(60, 35, 10), anchor="mm")
    if P.get("hindi"):       # a big Hindi line under the tag (owner, 22 Dec 2026: Hindi text as well)
        hp, hs = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf", 64
        fh = ImageFont.truetype(hp, hs, layout_engine=ImageFont.Layout.RAQM)
        while dr.textlength(P["hindi"], font=fh) > 800:
            hs -= 4
            fh = ImageFont.truetype(hp, hs, layout_engine=ImageFont.Layout.RAQM)
        stroke((790, 590), P["hindi"], fh, (255, 255, 255), "mm", 7)
    im.save(out, quality=92)


RESEARCH_MIN = {"sources": 8, "claims": 25, "uncertainties": 4, "voices": 2, "chronology": 12}


def research_problems(s: dict) -> list[str]:
    """Advisory depth check of the research block (owner, 20 Dec 2026: documentary style from deeper research).
    s["research"] = {"sources": [{"id","title","publisher","url","opened": bool}], "claims": [{"id","text","status","sources": [ids]}],
    "chronology": [{"when","what","claims": [ids]}], "uncertainties": [{"question","views": [str]}], "voices": [{"who","what","claim"}]}
    and every line carries "claims": [ids] (a pure hook or closing line carries "style": true instead)."""
    r = s.get("research")
    if not r:
        return ["no research block (sources, claims, chronology, uncertainties, voices): see the Documentary research and style section of shorts/CURIOUSLOOP_HISTORY_DOC.md"]
    out = []
    src = {x["id"]: x for x in r.get("sources", [])}
    opened = [x for x in src.values() if x.get("opened")]
    if len(opened) < RESEARCH_MIN["sources"]:
        out.append(f"{len(opened)} opened sources (at least {RESEARCH_MIN['sources']})")
    pubs = {x.get("publisher", "") for x in opened}
    if len(pubs) < 3:
        out.append(f"only {len(pubs)} different publishers among the opened sources (at least 3, so two pages are not one author's view)")
    claims = {c["id"]: c for c in r.get("claims", [])}
    if len(claims) < RESEARCH_MIN["claims"]:
        out.append(f"{len(claims)} claims (at least {RESEARCH_MIN['claims']})")
    for c in claims.values():
        if not c.get("sources") or any(x not in src for x in c["sources"]):
            out.append(f"claim {c['id']} has no valid source ids")
        if c.get("status") not in ("VERIFIED", "PARTIALLY VERIFIED", "DISPUTED", "LEGEND", "UNVERIFIED"):
            out.append(f"claim {c['id']} has no status")
        if c.get("status") == "VERIFIED" and len({src[x].get("publisher") for x in c.get("sources", []) if x in src}) < 2:
            out.append(f"claim {c['id']} is VERIFIED but not from two independent publishers")
    for k in ("uncertainties", "voices", "chronology"):
        if len(r.get(k, [])) < RESEARCH_MIN[k]:
            out.append(f"{len(r.get(k, []))} {k} (at least {RESEARCH_MIN[k]})")
    for i, ln in enumerate(s["lines"], 1):
        ids = ln.get("claims")
        if ids is None and not ln.get("style"):
            out.append(f"line {i} has no `claims` (or `style`: true for a pure hook or closing line)")
        elif ids and any(x not in claims for x in ids):
            out.append(f"line {i} cites an unknown claim id")
    used = {x for ln in s["lines"] for x in (ln.get("claims") or [])}
    if claims and len(used) < 0.6 * len(claims):
        out.append(f"only {len(used)} of {len(claims)} claims appear in the script (research that never reaches the film)")
    return out


def research_files(s: dict, out: Path) -> None:
    """Write research/sources.md, chronology.md, fact_check.md, historical_uncertainties.md beside the film job."""
    r = s["research"]
    d = out / "research"
    d.mkdir(parents=True, exist_ok=True)
    src = {x["id"]: x for x in r["sources"]}
    (d / "sources.md").write_text("# Sources\n\n" + "\n".join(
        f"- **{x['id']}** {x['title']} ({x.get('publisher', '')}) {x.get('url', '')} " + ("opened" if x.get("opened") else "NOT opened") for x in r["sources"]) + "\n", encoding="utf-8")
    (d / "chronology.md").write_text("# Chronology\n\n" + "\n".join(
        f"- **{x['when']}**: {x['what']} [{', '.join(x.get('claims', []))}]" for x in r["chronology"]) + "\n", encoding="utf-8")
    (d / "fact_check.md").write_text("# Fact check\n\n| Claim | Status | Sources |\n|---|---|---|\n" + "\n".join(
        f"| {c['id']} {c['text']} | {c['status']} | {', '.join(c['sources'])} |" for c in r["claims"]) + "\n", encoding="utf-8")
    (d / "historical_uncertainties.md").write_text("# Historical uncertainties\n\n" + "\n".join(
        f"## {u['question']}\n" + "\n".join(f"- {v}" for v in u["views"]) + "\n" for u in r["uncertainties"]) + "\n## Voices quoted or paraphrased\n" + "\n".join(
        f"- {v['who']}: {v['what']} [{v.get('claim', '')}]" for v in r["voices"]) + "\n", encoding="utf-8")


def card_problems(s: dict) -> list[str]:
    """Scene-card checks (cast bible, one frame per interacting characters, short tags, repetition)."""
    out, cast, lines = [], s.get("cast") or {}, s["lines"]
    for k, t in cast.items():
        if len(t.split()) > 40:
            out.append(f"cast '{k}': tag has {len(t.split())} words (at most 40, image prompts are capped near 220 words)")
    seen = {}
    for i, ln in enumerate(lines, 1):
        if ln.get("cast") is None:
            continue
        for k in ln["cast"]:
            if k not in cast:
                out.append(f"line {i}: cast '{k}' is not in the cast bible")
        miss = [f for f in ("layout", "light", "palette", "motion") if not ln.get(f)]
        if miss:
            out.append(f"line {i}: scene card needs {', '.join(miss)}")
        if len(ln["cast"]) > 3:
            out.append(f"line {i}: more than 3 cast members in one frame")
        key = (ln.get("light"), ln.get("palette"), ln.get("shot"))
        if key in seen:
            out.append(f"line {i}: same light, palette and shot as line {seen[key]} (change at least one)")
        seen[key] = i
    return out


FORMAL_HI = {"तत्पश्चात": "फिर / उसके बाद", "किंतु": "लेकिन", "परंतु": "लेकिन", "अतः": "इसलिए", "अर्थात": "यानी", "प्रायः": "अक्सर", "संभवतः": "शायद",
             "तथापि": "फिर भी", "यद्यपि": "हालाँकि", "अत्यंत": "बहुत", "प्रतीत": "लगता", "समक्ष": "सामने", "उपरांत": "बाद", "तदनुसार": "इसलिए",
             "अथवा": "या", "एवं": "और", "तथा": "और", "द्वारा": "से / ने", "सर्वाधिक": "सबसे ज़्यादा", "अनेक": "कई", "प्रारंभ": "शुरू", "समाप्त": "ख़त्म"}


def simple_hindi_problems(s: dict, max_words: int = 0) -> list[str]:
    """Advisory (owner, 22 Dec 2026: plain, easy, spoken Hindi like the reference transcript): one idea per sentence (at most `max_words` words),
    everyday words instead of formal Sanskrit ones, chapters that carry a story title."""
    import re
    out = []
    for i, ln in enumerate(s["lines"], 1):
        for sent in re.split(r"[।?!]+", ln["line"]):
            n = len(sent.split())
            if max_words and n > max_words:
                out.append(f"line {i}: a sentence of {n} words (at most {max_words}); split it: {sent.strip()[:40]}...")
        for w, alt in FORMAL_HI.items():
            if re.search(rf"(?<!\w){w}(?!\w)", ln["line"]):
                out.append(f"line {i}: formal word '{w}', say '{alt}'")
    ch = [ln.get("chapter") for ln in s["lines"] if ln.get("chapter")]
    if len(ch) < 5:
        out.append(f"only {len(ch)} chapters (a 10-15 minute film has 7-12, each with a story title, not a topic label)")
    return out


def freeze_problems(s: dict) -> list[str]:
    """A clip lasts 10 s: a line whose narration runs longer than its clips would freeze on the last frame (owner, 23 Dec 2026).
    Give such a line `extra` scenes (more clips for the same sentence) so that every clip carries at most about 9.3 s of narration."""
    out = []
    for i, ln in enumerate(s["lines"]):
        sec, m = line_seconds(ln), len(line_scenes(ln))
        if sec / m > 9.3:
            out.append(f"line {i}: about {sec:.0f} s of narration on {m} clip(s) would freeze; add {math.ceil(sec / 9.3) - m} `extra` scene(s) to this line")
    return out

WIDE_SHOTS = ("Wide shot", "Aerial shot", "High-angle shot", "Top-down shot")
CLOSE_SHOTS = ("Close-up", "Extreme close-up", "Close shot", "Medium close")
ANIMAL_WORDS = ("TIGER", "TIGRESS", "LEOPARD", "COBRA", "BEAR")
PREDATOR_WORDS = ("TIGER", "TIGRESS", "LEOPARD")
SIDE_BY_SIDE = ("sitting", "seated", "beside", "next to", "side by side", "together", "posing", "pose ", "standing over", "kneeling", "touching", "petting", "calm", "relaxed", "friendly")


def wildlife_rules_problems(s: dict) -> list[str]:
    """STRICT wildlife-documentary rules (owner, 24 Dec 2026), enforced for scripts with "rules_v2": true. Messages start with RULE:.
    1 at least 60% of the scenes are wide-family shots (Wide, Aerial, High-angle) and at most 12% are close shots;
    2 not human-focused: at most 55% of the scenes have a person in the cast and at least 30% show only nature or animals doing something;
    3 a live predator and a person never share a calm frame: such a scene must be a wide-family shot, show the person tiny, far or unaware, and never say
      sitting, beside, next to, side by side, together, posing, standing over, kneeling, touching, calm (no trophy pose, no friendly pairing)."""
    out, scenes = [], []
    for ln in s["lines"]:
        scenes.append(ln)
        scenes += [dict(e, line=ln["line"]) for e in ln.get("extra", [])]
    n = len(scenes)
    shot = lambda sc: sc.get("shot") or "?"
    human = lambda sc: [c for c in sc.get("cast", []) if not any(w in c for w in ANIMAL_WORDS)]
    wide = sum(1 for sc in scenes if shot(sc) in WIDE_SHOTS)
    close = sum(1 for sc in scenes if shot(sc) in CLOSE_SHOTS)
    people = sum(1 for sc in scenes if human(sc))
    nature = sum(1 for sc in scenes if not human(sc))
    if wide < 0.6 * n:
        out.append(f"RULE: only {wide} of {n} scenes are wide, aerial or high-angle shots (at least 60%)")
    if close > 0.12 * n:
        out.append(f"RULE: {close} of {n} scenes are close shots (at most 12%)")
    if people > 0.55 * n:
        out.append(f"RULE: {people} of {n} scenes have a person in the cast (at most 55%: show the land, the animals and what happens)")
    if nature < 0.30 * n:
        out.append(f"RULE: only {nature} of {n} scenes show no person (at least 30%)")
    for k, sc in enumerate(scenes, 1):
        pred = [c for c in sc.get("cast", []) if any(w in c for w in PREDATOR_WORDS)]
        if pred and human(sc):
            sub = sc.get("subject", "").lower()
            if shot(sc) not in WIDE_SHOTS and shot(sc) != "Silhouette shot":
                out.append(f"RULE: scene {k}: a tiger or leopard and a person in one frame must be a wide, aerial or high-angle shot (not {shot(sc)})")
            bad = [w for w in SIDE_BY_SIDE if w in sub]
            if bad:
                out.append(f"RULE: scene {k}: predator and person together must not be '{bad[0]}' (no calm pairing, no pose)")
            if "dead" not in sub and not any(w in sub for w in ("tiny", "far", "distance", "distant", "unaware", "small figure")):
                out.append(f"RULE: scene {k}: the person must be tiny, far, distant or unaware beside the predator")
    return out


def check(s: dict) -> list[str]:
    """Advisory problems of a script.json: shot and kind variety, documentary scene mix, research depth."""
    out, lines = research_problems(s) + card_problems(s) + simple_hindi_problems(s) + freeze_problems(s), s["lines"]
    if s.get("visual_style", "photoreal") not in VISUAL_STYLES:
        out.append(f"visual_style must be one of {', '.join(VISUAL_STYLES)}")
    if s.get("music", "none") not in ("none", *MUSIC_BEDS):
        out.append(f"music must be none or one of {', '.join(MUSIC_BEDS)}")
    if s.get("rules_v2"):
        out = wildlife_rules_problems(s) + out
    n = len(lines)
    from collections import Counter
    shots = Counter((ln.get("shot") or KINDS.get(ln.get("kind", ""), {}).get("shot") or "?") for ln in lines)
    out += [f"shot type '{k}' is used {v} times of {n} (at most a third)" for k, v in shots.items() if v > n / 3]
    kinds = Counter(ln.get("kind", "") for ln in lines)
    if s.get("series") == "jungle":
        if kinds.get("forest", 0) + kinds.get("river", 0) + kinds.get("night", 0) < 6:
            out.append("fewer than 6 forest, river or night establishing shots")
        if kinds.get("tiger", 0) + kinds.get("tiger-close", 0) + kinds.get("leopard", 0) + kinds.get("leopard-close", 0) < 6:
            out.append("fewer than 6 tiger scenes (the episode is about the animal)")
        return out
    if kinds.get("war", 0) + kinds.get("siege", 0) < KIND_QUOTAS["war+siege"]:
        out.append(f"only {kinds.get('war', 0) + kinds.get('siege', 0)} war or siege scenes (advisory: at least {KIND_QUOTAS['war+siege']} for a war or empire topic)")
    if kinds.get("map", 0) < KIND_QUOTAS["map"]:
        out.append(f"only {kinds.get('map', 0)} map scenes (advisory: at least {KIND_QUOTAS['map']}; open every chapter that moves across geography with a map)")
    if not kinds.get("artifact", 0):
        out.append("no artifact close-up (coins, a weapon, a scroll)")
    bad = [k for k in kinds if k and k not in SERIES[s.get("series", "history")]["kinds"]]
    out += [f"unknown kind '{k}'" for k in bad]
    return out


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[0] == "research":
        research_files(load(argv[1]), Path(argv[2]))
        print(f"research files written to {argv[2]}/research")
        return 0
    if len(argv) >= 2 and argv[0] == "check":
        problems = check(load(argv[1]))
        print("\n".join((p if p.startswith("RULE:") else f"NOTE: {p}") for p in problems) or "SCRIPT OK")
        return 1 if any(p.startswith("RULE:") for p in problems) else 0
    if len(argv) >= 5 and argv[0] == "poster":
        poster(load(argv[1]), argv[2], argv[3], argv[4])
        return 0
    if len(argv) < 3 or argv[0] not in ("build", "compose", "film", "thumb"):
        print(__doc__)
        return 2
    s = load(argv[1])
    if argv[0] == "build":
        out = Path(argv[2])
        out.mkdir(parents=True, exist_ok=True)
        hard = [p for p in wildlife_rules_problems(s) if s.get("rules_v2")]
        if hard:
            raise SystemExit("\n".join(hard))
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
        f = film(s, load(argv[2]), argv[4:])
        Path(argv[3]).mkdir(parents=True, exist_ok=True)
        (Path(argv[3]) / "film.json").write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"film.json: {len(f['beats'])} lines, {sum(f['durations']):.0f} s of narration")
    else:
        thumb(s, argv[2], argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
