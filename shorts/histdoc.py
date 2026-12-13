"""StorySutra Hindi history documentaries (owner, 14 Dec 2026: two a week, following the "History Climax" master prompt,
strategy/history-doc-master-prompt.md). One source file per film, doc.json, holds everything; this module checks it and
writes every deliverable the master prompt asks for, the VideoExpress jobs and the docfilm job.

    python -m shorts.histdoc check  jobs/storysutra-doc/<film>/doc.json
    python -m shorts.histdoc render jobs/storysutra-doc/<film>/doc.json          (01_script.md ... 11_qa_report.md, ve_*.json)
    python -m shorts.histdoc film   jobs/storysutra-doc/<film>/doc.json durations.json narration1.mp4-url [...]   (film.json)

Mapping of the master prompt onto this repository's pipeline (rule 43: every video is made in VideoExpress):
- "Videously image prompt" = the image step of VideoExpress's image-to-video route (`image_prompt`); the image is drawn there.
- "VideoExpress motion prompt" = the `video_prompt` that animates that image (one per scene, 10 s clip).
- Narration = Videosly voice `hin-advait-male`, one segment per line, so its scene list gives exact line lengths.
- Edit and upload = shorts/docfilm.py (stretched clips, no frozen frames, pan/zoom, crossfades, labels, end screen,
  chapters, custom thumbnail) via docfilm.yml to the StorySutra channel (key `storybook`).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

WPS = 2.35                     # Hindi narrator words per second (calibrate from each run's Videosly scene list)
LINE_WORDS = (14, 33)          # a line must fit one 10 s clip stretched at most 1.5x (docfilm allows 2-15 s)
RUNTIME_MIN = (12.5, 25.0)     # minutes of narration before the end screen
STATUSES = ("VERIFIED", "PARTIALLY VERIFIED", "DISPUTED", "LEGEND", "UNVERIFIED")
STAGES = ("THE GREAT MYSTERY", "THE LAND BEFORE THE LEGEND", "THE RISE OF POWER", "THE ARRIVAL OF NEW POWERS",
          "THE GOLDEN AGE AND TRANSFORMATION", "THE CONFLICT", "THE HISTORICAL CLIMAX", "THE LEGACY")
SHOTS = ("extreme close-up", "close-up", "close shot", "medium close", "medium shot", "wide shot", "high-angle", "low-angle",
         "over-the-shoulder", "aerial", "top-down", "profile", "silhouette", "point-of-view")
TRANSITIONS = ("match_on_action", "camera_move_bridge", "time_or_place_jump", "exit_and_entry")
CLIP_URL = "https://raw.githubusercontent.com/NayanKabiraj/blank-app/videoexpress-out/{title}_clip{n:02d}_final.mp4"
FIXED_IMAGE = ("Finely detailed digital historical oil painting with an epic illustrated movie-poster feel: crisp architectural "
               "detail, rich textures of stone, silk, brass and leaves, realistic faces and hands, dramatic cinematic light and "
               "layered depth, period-accurate costume, weapons and buildings only. Every sign, flag, banner, page and "
               "inscription in the picture is plain, with blank surfaces.")
MOTION_RULES = ("The motion stays slow and realistic like a documentary camera on a steady rig: faces keep their shape and "
                "features, buildings keep their straight lines and proportions, people move gently and naturally, cloth, smoke, water "
                "and leaves move softly, and the whole shot ends calm and steady.")


def load(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def words(s: str) -> int:
    return len((s or "").split())


def slug_title(doc: dict, part: str) -> str:
    return f"StorySutra doc {doc['slug']} part {part}"


def parts(doc: dict) -> list[tuple[str, list[dict]]]:
    """Scenes split into VideoExpress jobs of at most 40 (the runner takes up to 60; smaller jobs fail smaller)."""
    sc, size = doc["scenes"], doc.get("job_size", 36)
    names = "ABCDEFGH"
    return [(names[k], sc[i:i + size]) for k, i in enumerate(range(0, len(sc), size))]


def clip_url(doc: dict, scene_id: str) -> str:
    for part, scs in parts(doc):
        for n, s in enumerate(scs, 1):
            if s["id"] == scene_id:
                return CLIP_URL.format(title=slug_title(doc, part).replace(" ", "_"), n=n)
    raise KeyError(scene_id)


def thumb_clip_url(doc: dict, k: int) -> str:
    """Thumbnail backgrounds are made as the last scenes of the last job (their first frame is the clean version A)."""
    last, scs = parts(doc)[-1]
    return CLIP_URL.format(title=slug_title(doc, last).replace(" ", "_"), n=len(scs) + k + 1)


def place(doc: dict, key: str) -> str:
    return doc["places"].get(key, key)


def char_tags(doc: dict, ids: list[str]) -> list[str]:
    by = {c["id"]: c for c in doc.get("characters", [])}
    return [by[i]["tag"] for i in ids if i in by]


def image_prompt(doc: dict, s: dict) -> str:
    tags = " ".join(f"The figure is {t}." for t in char_tags(doc, s.get("characters", [])))
    return (f"{doc['style']} {s['shot']} {s['subject']} {tags} {place(doc, s['place'])} Period: {s['period']}. "
            f"The light is {s['light']}. Colours: {doc['palette']}. {FIXED_IMAGE} Widescreen landscape composition.").replace("  ", " ")


def motion_prompt(doc: dict, s: dict) -> str:
    a, b, c = s["motion"]
    shotname = s["shot"].split(" ", 1)[1] if s["shot"].lower().startswith(("a ", "an ")) else s["shot"]
    tags = " ".join(f"The figure stays {t}." for t in char_tags(doc, s.get("characters", [])))
    return (f"The {shotname} {s['camera']}. Initially {a}. A moment later {b}. Then {c}. {tags} {MOTION_RULES} "
            f"No one speaks; only {s['ambience']} are heard. {doc['style']}").replace("  ", " ")


def thumb_scene(doc: dict, t: dict) -> dict:
    tags = " ".join(f"The figure is {x}." for x in char_tags(doc, t.get("characters", [])))
    ip = (f"{doc['style']} A dense multi-layered epic history collage in widescreen: {t['background']} {tags} "
          f"The {t['title_space']} is kept open and calm, a plain dark sky with nothing in it, reserved for a title. "
          f"Colours: {doc['palette']}. {FIXED_IMAGE} Widescreen landscape composition.")
    vp = (f"The wide shot holds almost still on the collage. Initially the clouds drift slowly. A moment later light glints "
          f"on the stone and metal. Then the flags and water move gently. {MOTION_RULES} No one speaks; only a soft wind "
          f"is heard. {doc['style']}")
    return {"image_prompt": ip, "video_prompt": vp, "seconds": 10}


def ve_jobs(doc: dict) -> dict[str, dict]:
    jobs, all_parts = {}, parts(doc)
    for k, (part, scs) in enumerate(all_parts):
        scenes = []
        for i, s in enumerate(scs):
            sc = {"image_prompt": image_prompt(doc, s), "video_prompt": motion_prompt(doc, s), "seconds": 10}
            ch = next((c for c in doc["chapters"] if c["first_scene"] == s["id"]), None)
            if ch:
                sc["chapter"] = ch["title"][:60]
            if i < len(scs) - 1 or k == len(all_parts) - 1:
                sc["transition"] = TRANSITIONS[i % 4]
            scenes.append(sc)
        if k == len(all_parts) - 1:
            for j, t in enumerate(doc["thumbnails"]):
                th = thumb_scene(doc, t)
                if j < len(doc["thumbnails"]) - 1:
                    th["transition"] = TRANSITIONS[j % 4]
                scenes.append(th)
        jobs[part] = {
            "title": slug_title(doc, part), "kind": "documentary", "channel": "storybook", "ratio": "16:9",
            "length": 10 * len(scenes), "clips_only": True, "outro": False, "language": "hi", "music": False, "ambient": True,
            "style": doc["style"], "notes": f"Hindi history documentary '{doc['topic']}' part {part} (shorts/histdoc.py).",
            "upload": {"title": doc["packaging"]["titles"][doc["packaging"]["recommended"]][:95], "description": doc["packaging"]["description"][:300],
                       "tags": doc["packaging"]["tags"][:8]},
            "research": {"lesson": doc["lesson"], "claims": [{"text": c["text"], "status": c["status"],
                         "sources": [src_by(doc)[x]["url"] for x in c["sources"] if x in src_by(doc)]} for c in doc["claims"]]},
            "scenes": scenes,
        }
    return jobs


def src_by(doc: dict) -> dict:
    return {s["id"]: s for s in doc["sources"]}


def check(doc: dict) -> list[str]:
    out = []
    for k in ("slug", "topic", "lesson", "style", "palette", "places", "sources", "claims", "chapters", "scenes", "thumbnails", "packaging", "end", "narrator"):
        if not doc.get(k):
            out.append(f"{k} is required")
    if out:
        return out
    ids = [s["id"] for s in doc["scenes"]]
    if len(ids) != len(set(ids)):
        out.append("scene ids must be unique")
    srcs, claims = src_by(doc), {c["id"]: c for c in doc["claims"]}
    for c in doc["claims"]:
        if c["status"] not in STATUSES:
            out.append(f"claim {c['id']}: status must be one of {STATUSES}")
        if any(x not in srcs for x in c["sources"]):
            out.append(f"claim {c['id']}: unknown source id")
        if c["status"] == "VERIFIED" and len([x for x in c["sources"] if srcs.get(x, {}).get("opened")]) < 2:
            out.append(f"claim {c['id']}: VERIFIED needs two opened sources (rule 4)")
    chap_first = {c["first_scene"] for c in doc["chapters"]}
    if ids and ids[0] not in chap_first:
        out.append("the first scene must start a chapter (YouTube chapters start at 0:00)")
    if any(f not in ids for f in chap_first):
        out.append("a chapter points to an unknown scene")
    order = [ids.index(c["first_scene"]) for c in doc["chapters"] if c["first_scene"] in ids]
    if order != sorted(order):
        out.append("chapters are out of scene order")
    if any(c.get("stage") not in STAGES for c in doc["chapters"]):
        out.append(f"every chapter names its stage: {STAGES}")
    total = 0
    for s in doc["scenes"]:
        w = words(s.get("line", ""))
        total += w
        if not LINE_WORDS[0] <= w <= LINE_WORDS[1]:
            out.append(f"{s['id']}: line has {w} words (fits one clip at {LINE_WORDS[0]}-{LINE_WORDS[1]})")
        for k in ("period", "shot", "subject", "place", "light", "camera", "motion", "ambience"):
            if not s.get(k):
                out.append(f"{s['id']}: {k} is required")
        if s.get("shot") and not any(t in s["shot"].lower() for t in SHOTS):
            out.append(f"{s['id']}: shot must name a shot type ({', '.join(SHOTS[:6])} ...)")
        if len(s.get("motion") or []) != 3:
            out.append(f"{s['id']}: motion needs three beats")
        for cid in s.get("claims", []):
            c = claims.get(cid)
            if not c:
                out.append(f"{s['id']}: unknown claim {cid}")
            elif c["status"] in ("DISPUTED", "LEGEND") and s.get("framing") not in ("disputed", "legend"):
                out.append(f"{s['id']}: tells claim {cid} ({c['status']}) so it needs framing 'disputed' or 'legend' and words that say so")
        for ch in s.get("characters", []):
            if ch not in {c["id"] for c in doc.get("characters", [])}:
                out.append(f"{s['id']}: unknown character {ch}")
    mins = total / WPS / 60
    if not RUNTIME_MIN[0] <= mins <= RUNTIME_MIN[1]:
        out.append(f"narration is about {mins:.1f} min (want {RUNTIME_MIN[0]}-{RUNTIME_MIN[1]})")
    shots = [next((t for t in SHOTS if t in s["shot"].lower()), "?") for s in doc["scenes"]]
    if shots and max(shots.count(t) for t in set(shots)) > len(shots) // 3:
        out.append("one shot type is used on more than a third of the scenes")
    p = doc["packaging"]
    if len(p.get("titles", [])) != 5 or not 0 <= p.get("recommended", -1) < 5:
        out.append("packaging needs five titles and a recommended index")
    if any(len(t.split(" #")[0]) > 65 for t in p.get("titles", [])):
        out.append("titles are at most 65 characters before the hashtags (rule 12)")
    if not 5 <= len(p.get("tags", [])) <= 8:
        out.append("5-8 tags (rule 12)")
    for k in ("description", "question", "pinned_comment", "keywords"):
        if not p.get(k):
            out.append(f"packaging.{k} is required")
    if len(doc["thumbnails"]) != 3 or sum(1 for t in doc["thumbnails"] if t.get("pick")) != 1:
        out.append("three thumbnail concepts, exactly one with pick true")
    for t in doc["thumbnails"]:
        for k in ("id", "concept", "background", "title_space", "main", "small", "promise"):
            if not t.get(k):
                out.append(f"thumbnail {t.get('id')}: {k} is required")
        if set(t.get("characters", [])) - {c["id"] for c in doc.get("characters", [])}:
            out.append(f"thumbnail {t.get('id')}: unknown character")
    if not out:
        from .videoexpress import plan
        for part, job in ve_jobs(doc).items():
            out += [f"VideoExpress job {part}: {x}" for x in plan.validate(job)]
    return out


def estimate(doc: dict) -> dict:
    total = sum(words(s["line"]) for s in doc["scenes"])
    return {"lines": len(doc["scenes"]), "words": total, "minutes": round(total / WPS / 60, 1)}


# ---------------------------------------------------------------- deliverables (master prompt section 10)

def _md_table(rows: list[list[str]], head: list[str]) -> str:
    esc = lambda x: str(x).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows])


def render(doc: dict, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    (out / "config").mkdir(exist_ok=True)
    srcs, claims, written = src_by(doc), {c["id"]: c for c in doc["claims"]}, []

    def w(name: str, text: str):
        p = out / name
        p.write_text(text.rstrip() + "\n", encoding="utf-8")
        written.append(p)

    chap_of = {}
    cur = None
    for s in doc["scenes"]:
        cur = next((c for c in doc["chapters"] if c["first_scene"] == s["id"]), cur)
        chap_of[s["id"]] = cur
    est = estimate(doc)
    # 01 script
    lines = [f"# {doc['topic']} — हिंदी स्क्रिप्ट", "", f"About {est['minutes']} min of narration, {est['lines']} lines, {est['words']} words "
             f"(narrator `{doc['narrator']}`, about {WPS} words a second). Each line is one scene and one clip.", ""]
    if doc.get("pronunciations"):
        lines += ["## उच्चारण (pronunciation)", "", _md_table([[p["word"], p["say"]] for p in doc["pronunciations"]], ["Name", "Say it"]), ""]
    for s in doc["scenes"]:
        c = chap_of[s["id"]]
        if c and c["first_scene"] == s["id"]:
            lines += [f"## {c['title']}  ·  {c['stage']}", ""]
        tag = f" _({s['framing']})_" if s.get("framing") else ""
        lines.append(f"**{s['id']}** {s['line']}{tag}  `claims: {', '.join(s.get('claims', [])) or '-'}`")
        lines.append("")
    w("01_script.md", "\n".join(lines))
    # 02 image prompts
    imgs = [{"scene_id": s["id"], "chapter": chap_of[s["id"]]["title"], "period": s["period"], "main_subject": s["subject"],
             "camera_framing": s["shot"], "environment": place(doc, s["place"]), "lighting": s["light"], "palette": doc["palette"],
             "characters": s.get("characters", []), "aspect_ratio": "16:9", "prompt": image_prompt(doc, s)} for s in doc["scenes"]]
    w("02_image_prompts.json", json.dumps(imgs, ensure_ascii=False, indent=1))
    w("02_image_prompts.md", "\n\n".join([f"# Image prompts ({len(imgs)})", "Copy-ready. In this repository they run as the image step of "
      "VideoExpress image-to-video (rule 43); the same text works in any 16:9 image generator."] +
      [f"### {i['scene_id']} · {i['chapter']} · {i['period']}\n\n{i['prompt']}" for i in imgs]))
    # 03 motion prompts
    mots = [{"scene_id": s["id"], "input_image": f"{s['id']} (02_image_prompts)", "main_motion": "; ".join(s["motion"]),
             "camera_motion": s["camera"], "clip_seconds": 10, "pacing": "slow documentary", "negative_constraints":
             "faces keep their shape; buildings keep their lines; no sudden camera moves", "prompt": motion_prompt(doc, s)} for s in doc["scenes"]]
    w("03_motion_prompts.json", json.dumps(mots, ensure_ascii=False, indent=1))
    w("03_motion_prompts.md", "\n\n".join([f"# Motion prompts ({len(mots)}), one per image"] +
      [f"### {m['scene_id']}\n\n{m['prompt']}" for m in mots]))
    # 04 metadata
    p = doc["packaging"]
    w("04_metadata.md", "\n".join(["# YouTube packaging", "", "## Titles", *[f"{i + 1}. {t}{'  ← recommended' if i == p['recommended'] else ''}" for i, t in enumerate(p["titles"])],
      "", "## Description", "", p["description"], "", "## Chapters", "", "Written from the real line timings by `shorts.histdoc film` into film.json; "
      "the uploaded description carries them.", "", *[f"- {c['title']}" for c in doc["chapters"]], "", "## Tags", "", ", ".join(p["tags"]), "",
      "## Keywords", "", ", ".join(p["keywords"]), "", "## Discussion question", "", p["question"], "", "## Pinned comment", "", p["pinned_comment"]]))
    # 05 thumbnails
    th = ["# Thumbnails", "", "Each concept has two versions: **A** the clean background (first frame of its VideoExpress clip, title space kept empty) "
          "and **B** the same picture with the exact title drawn by `shorts.histdoc thumbs` in Noto Serif Devanagari (no AI lettering).", ""]
    for k, t in enumerate(doc["thumbnails"]):
        th += [f"## {t['id']} — {t['concept']}{'  ← used' if t.get('pick') else ''}", "", f"- Text: **{t['main']}** / {t['small']} / red box: {t['promise']}",
               f"- Background clip: {thumb_clip_url(doc, k)}", "", "Prompt (version A):", "", thumb_scene(doc, t)["image_prompt"], ""]
    w("05_thumbnails.md", "\n".join(th))
    # 06 research
    rows = [[c["id"], c["text"], "; ".join(f"{srcs[x]['title']} ({srcs[x]['publisher']}) {srcs[x]['url']}" for x in c["sources"] if x in srcs),
             c["status"], c.get("confidence", "-"), "disputed" if c["status"] in ("DISPUTED", "LEGEND") else "undisputed"] for c in doc["claims"]]
    w("06_research_sources.md", "\n".join(["# Source register", "", "VERIFIED = two independent pages actually opened; PARTIALLY VERIFIED = one; "
      "DISPUTED / LEGEND are told as such in the script (scene `framing`).", "", _md_table(rows, ["Claim", "Historical claim", "Sources", "Status", "Confidence", "Disputed"]),
      "", "## Sources", "", _md_table([[s["id"], s["title"], s["publisher"], s["url"], s.get("date", "-"), "opened" if s.get("opened") else "not opened"] for s in doc["sources"]],
      ["ID", "Title", "Publisher", "URL", "Date", "Read"])]))
    # 07 style, 08 characters
    w("07_visual_style_guide.md", "\n".join(["# Visual style bible", "", f"**Shared style sentence (in every prompt):** {doc['style']}", "",
      f"**Palette:** {doc['palette']}", "", f"**Rendering rules:** {FIXED_IMAGE}", "", f"**Motion rules:** {MOTION_RULES}", "", "## Recurring places (same wording every time)", "",
      *[f"- `{k}`: {v}" for k, v in doc["places"].items()], "", "## Never show", "", *[f"- {x}" for x in doc.get("never_show", [])]]))
    w("08_character_reference.md", "\n".join(["# Character reference", "", "Each figure's tag is repeated word for word in every prompt that shows him, "
      "so VideoExpress draws the same person. These are historically informed artistic reconstructions, not portraits.", ""] +
      [f"## {c['name']}\n\n- Tag: {c['tag']}\n- Basis: {c.get('basis', '-')}\n- Pronunciation: {c.get('say', '-')}\n" for c in doc.get("characters", [])]))
    # 09 checklist
    w("09_production_checklist.md", "\n".join(["# Production checklist", "", "- [ ] `python -m shorts.histdoc check doc.json` passes",
      "- [ ] SEO: `seo-research.yml` (hl=hi, gl=IN) on the topic's search phrases; tags and title hashtags from it",
      "- [ ] VideoExpress: `ve_*.json` dispatched ONCE to `videoexpress.yml` (`job_files`, `publish` false); one frame per clip checked",
      "- [ ] Videosly: clips not needed; narration videos of at most 30 lines each, one segment per line, no passage, voice "
      f"`{doc['narrator']}`, captions none, music none, sound effects off, 16:9; scene durations read with `videosly_open_video`",
      "- [ ] `python -m shorts.histdoc film doc.json durations.json <narration links>` writes film.json",
      "- [ ] `python -m shorts.histdoc thumbs doc.json` draws thumbnail versions B; the picked one is thumbnail.jpg",
      "- [ ] `docfilm.yml` (film = film.json, yt_channel storybook): build, freeze gate, upload, release slot; read video_id and release",
      "- [ ] If the thumbnail is refused: verify the channel, then `docfilm.yml` with `thumbnail_for`"]))
    # 10 manifest + config
    man = {"slug": doc["slug"], "scenes": [{"scene_id": s["id"], "clip": clip_url(doc, s["id"])} for s in doc["scenes"]],
           "thumbnails": [{"id": t["id"], "clip": thumb_clip_url(doc, k), "version_a": f"thumb_{t['id']}_A.jpg", "version_b": f"thumb_{t['id']}_B.jpg"}
                          for k, t in enumerate(doc["thumbnails"])],
           "videoexpress_jobs": [f"ve_{p}.json" for p, _ in parts(doc)], "film": "film.json", "note": "Assets are links, not files: rule 41 keeps MP4s out of git."}
    w("10_asset_manifest.json", json.dumps(man, ensure_ascii=False, indent=1))
    w("config/production_config.json", json.dumps({"language": "hi", "channel": "storybook", "narrator": doc["narrator"], "ratio": "16:9", "clip_seconds": 10,
      "words_per_second": WPS, "job_size": doc.get("job_size", 36), "release": "next free StorySutra slot (rule 33)", "ai_label": True}, indent=1))
    for part, job in ve_jobs(doc).items():
        w(f"ve_{part}.json", json.dumps(job, ensure_ascii=False, indent=1))
    w("README.md", "\n".join([f"# {doc['topic']}", "", doc["lesson"], "", f"{est['lines']} scenes, about {est['minutes']} min. Source of truth: `doc.json`; "
      "every other file here is written by `python -m shorts.histdoc render doc.json`. Read 09_production_checklist.md next."]))
    w("CLAUDE.md", "Edit `doc.json` only, then run `python -m shorts.histdoc render doc.json`; never hand-edit the generated files. "
      "Rules: CLAUDE.md rule 49 and shorts/STORYSUTRA_HISTORY_DOC.md.")
    # 11 QA
    problems = check(doc)
    dup = len(imgs) != len(mots) or [i["scene_id"] for i in imgs] != [m["scene_id"] for m in mots]
    for p_ in written:
        if p_.suffix == ".json":
            json.loads(p_.read_text(encoding="utf-8"))
    unverified = [c["id"] for c in doc["claims"] if c["status"] != "VERIFIED"]
    w("11_qa_report.md", "\n".join(["# QA report", "", f"- Scenes: {est['lines']}, unique ids: {len(set(s['id'] for s in doc['scenes'])) == est['lines']}",
      f"- Image prompts: {len(imgs)}, motion prompts: {len(mots)}, one-to-one: {not dup}", f"- Narration: {est['words']} words, about {est['minutes']} min",
      f"- Chapters: {len(doc['chapters'])}, in order: {'chapters are out of scene order' not in problems}", f"- Thumbnail concepts: {len(doc['thumbnails'])} (versions A and B each)",
      "- JSON files parse: yes", f"- Claims not VERIFIED (told with care or as accounts): {', '.join(unverified) or 'none'}",
      "", "## Unresolved", "", *([f"- {x}" for x in problems] or ["- none"])]))
    return written


def film(doc: dict, durations: list[float], narration: list[str]) -> dict:
    if len(durations) != len(doc["scenes"]):
        raise ValueError(f"{len(durations)} durations for {len(doc['scenes'])} scenes")
    first = {c["first_scene"]: c["title"] for c in doc["chapters"]}
    pick = next(t for t in doc["thumbnails"] if t.get("pick"))
    p = doc["packaging"]
    return {"title": p["titles"][p["recommended"]], "description": p["description"] + ("\n\n" + " ".join(p.get("hashtags", [])) if p.get("hashtags") else ""),
            "tags": p["tags"], "lang": "hi", "privacy": doc.get("privacy", "public"), "topic": doc["topic"], "narration": narration,
            "durations": durations,
            "beats": [{"clip": clip_url(doc, s["id"]), "text": s["line"], "chapter": first.get(s["id"]), "label": s.get("label")} for s in doc["scenes"]],
            "title_card": doc.get("title_card") or pick["main"], "end": {"clip": clip_url(doc, doc["end"]["scene"]), "channel": doc["end"]["channel"], "line": doc["end"]["line"]},
            "thumbnail": "thumbnail.jpg", "sources": sorted({src_by(doc)[x]["title"] for c in doc["claims"] for x in c["sources"]})}


def thumbs(doc: dict, folder: Path) -> list[Path]:
    """Version B of each concept: the clean first frame of its clip with the exact Hindi title (libass, Noto Serif Devanagari)."""
    import subprocess
    out = []
    for k, t in enumerate(doc["thumbnails"]):
        a = folder / f"thumb_{t['id']}_A.jpg"
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", "0.05", "-i", thumb_clip_url(doc, k), "-frames:v", "1", "-vf", "scale=1280:720", str(a)])
        align, x = {"left": (7, 60), "right": (9, 60), "centre": (8, 0)}[t.get("text_side", "centre")]
        ass = folder / f"thumb_{t['id']}.ass"
        ass.write_text("\n".join(["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: big,Noto Serif Devanagari,190,&H0000D7FF,&H00FFFFFF,&H00101010,&HA0000000,1,0,0,0,100,100,0,0,1,9,7,{align},{x},{x},70,1",
            f"Style: small,Noto Serif Devanagari,76,&H00F0FAFF,&H00FFFFFF,&H00101010,&HA0000000,1,0,0,0,100,100,0,0,1,6,5,{align},{x},{x},240,1",
            f"Style: box,Noto Sans Devanagari,46,&H00FFFFFF,&H00FFFFFF,&H001C1CB0,&H00000000,1,0,0,0,100,100,0,0,3,12,0,{align - 6 if align > 6 else 2},{x},{x},50,1",
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
            f"Dialogue: 0,0:00:00.00,0:00:05.00,big,,0,0,0,,{t['main']}",
            f"Dialogue: 0,0:00:00.00,0:00:05.00,small,,0,0,0,,{t['small']}",
            f"Dialogue: 0,0:00:00.00,0:00:05.00,box,,0,0,0,,{t['promise']}"]) + "\n", encoding="utf-8")
        b = folder / f"thumb_{t['id']}_B.jpg"
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-vf", f"ass={ass}", "-frames:v", "1", "-q:v", "3", str(b)])
        ass.unlink()
        out += [a, b]
        if t.get("pick"):
            (folder / "thumbnail.jpg").write_bytes(b.read_bytes())
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "render", "film", "thumbs"):
        print(__doc__)
        return 2
    path = Path(argv[1])
    doc = load(path)
    if argv[0] == "check":
        problems = check(doc)
        print("\n".join(f"PROBLEM: {p}" for p in problems) or f"DOC OK: {estimate(doc)}")
        return 1 if problems else 0
    if argv[0] == "render":
        for p in render(doc, path.parent):
            print(p)
        return 0
    if argv[0] == "thumbs":
        for p in thumbs(doc, path.parent):
            print(p)
        return 0
    f = film(doc, json.loads(Path(argv[2]).read_text()), argv[3:])
    (path.parent / "film.json").write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(path.parent / "film.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
