"""Job schema, validation and prompt lint for the VideoExpress workflow (system prompt sections 0, 4, 5, 6 and 7)."""
from __future__ import annotations

import json
import re
from pathlib import Path

RATIOS = ("9:16", "16:9")                          # never 1:1 or other ratios (section 0)
LENGTHS = {10: 1, 20: 2, 30: 3, 40: 4, 50: 5, 60: 6}      # seconds -> number of 10 s scenes (10 s is the longest clip the site makes)
TRANSITIONS = ("match_on_action", "camera_move_bridge", "exit_and_entry", "time_or_place_jump")
IMAGE_WORDS = (100, 240)                           # the prompt asks for about 120-220 words
VIDEO_WORDS = (70, 190)                            # about 90-170 words
MAX_DIALOGUE_WORDS = 20                            # per 10 s clip (about 2.5 words a second)
BOOSTERS = re.compile(r"\b(8k|4k|masterpiece|ultra[- ]?hd|highly detailed|best quality|trending on)\b", re.I)
TIMESTAMP = re.compile(r"\b\d{1,2}:\d{2}\b|\bat \d+(\.\d+)?\s?s\b", re.I)
LABEL = re.compile(r"^\s*(camera|audio|sound|action|shot|scene|beat)\s*[:\-]", re.I | re.M)
BULLET = re.compile(r"^\s*([-*•]|\d+[.)])\s+", re.M)
NEGATIVE = re.compile(r"\b(no|without|avoid|don't|do not)\b[^.]{0,40}\b(blur|extra (fingers|limbs)|distortion|artifacts|watermark|text)\b", re.I)
DURATION = re.compile(r"\b\d+\s*(seconds?|secs?)\b|\b(720|1080|2160)p\b|\b9:16\b|\b16:9\b", re.I)
TOOLS = re.compile(r"\b(sora|veo|kling|runway|pika|midjourney|dall-?e)\b", re.I)


def words(text: str) -> int:
    return len(re.findall(r"[\w'-]+", text))


def load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


CLOSING_LINE = "Thanks for watching the video! Please like, share and subscribe to watch more interesting videos like this."   # CLAUDE.md rule 8


def outro_scene(job: dict) -> dict:
    """The automatic last clip (rule 8): the last scene's picture again, the characters wave goodbye and the narrator says the closing line. Disable with "outro": false."""
    last = job["scenes"][-1]
    tags = [c["tag"] for c in job.get("characters", []) if c.get("name") != last.get("solo")]
    who = " and ".join(tags) if tags else "the characters"
    vid = (f"The shot holds in the same place and light as the previous scene. Initially {who}, turn toward the camera and wave goodbye with big warm smiles. "
           "A moment later they nod happily and the light glows a little warmer around them. Then everything settles into a calm, friendly final pose. "
           "The camera stays almost still and ends on the same framing with a soft golden glow. Gentle music-box chimes, a soft breeze and a warm hush fill the air.")
    return {"image_prompt": last["image_prompt"], "video_prompt": vid, "narration": CLOSING_LINE}


def full_video_prompt(sc: dict) -> str:
    """The video prompt as submitted: the scene's video_prompt plus its narration line (the narrator is heard over the clip)."""
    vp = (sc.get("video_prompt") or "").strip()
    nar = (sc.get("narration") or "").strip()
    if nar:
        vp = f'{vp} A calm storyteller narrates in English, "{nar}"'
    return vp


def dialogue_words(prompt: str) -> int:
    return sum(words(q) for q in re.findall(r"[\"“]([^\"”]+)[\"”]", prompt))


def validate(job: dict) -> list[str]:
    """Every problem found, as readable sentences. Empty = the job may be run."""
    out: list[str] = []
    if not (job.get("title") or "").strip():
        out.append("title is required (used for the project and file names)")
    if job.get("ratio") not in RATIOS:
        out.append(f"ratio must be one of {', '.join(RATIOS)} (got {job.get('ratio')!r})")
    n = LENGTHS.get(job.get("length"))
    if n is None:
        out.append(f"length must be one of {', '.join(map(str, LENGTHS))} (seconds, 10 s per scene), got {job.get('length')!r}")
    chars = job.get("characters") or []
    if not 1 <= len(chars) <= 3:
        out.append("one to three characters are required (they differ from story to story; each is generated from its identity tag, no reference photo needed)")
    for i, c in enumerate(chars, 1):
        if not (c.get("name") and c.get("tag")):
            out.append(f"character {i} needs a name and a tag (the fixed identity tag repeated word for word in every prompt)")
        elif len(c["tag"].split()) < 8:
            out.append(f"character {i}: the identity tag is too thin; give species, colours, clothes or marks (at least 8 words)")
    scenes = job.get("scenes") or []
    if n is not None and len(scenes) != n:
        out.append(f"a {job.get('length')} s video needs {n} scene(s), the job has {len(scenes)}")
    for i, sc in enumerate(scenes, 1):
        w = f"scene {i}"
        ip, vp = (sc.get("image_prompt") or "").strip(), (sc.get("video_prompt") or "").strip()
        if not ip or not vp:
            out.append(f"{w}: image_prompt and video_prompt are both required")
            continue
        if not IMAGE_WORDS[0] <= words(ip) <= IMAGE_WORDS[1]:
            out.append(f"{w}: image_prompt has {words(ip)} words, expected about 120-220")
        if not VIDEO_WORDS[0] <= words(vp) <= VIDEO_WORDS[1]:
            out.append(f"{w}: video_prompt has {words(vp)} words, expected about 90-170")
        solo = sc.get("solo")                      # a solo beat may leave the other character out
        for c in chars:
            tag = c.get("tag", "")
            if tag and c.get("name") != solo:
                if tag not in ip:
                    out.append(f"{w}: image_prompt must repeat {c.get('name')}'s identity tag word for word")
                if tag not in vp:
                    out.append(f"{w}: video_prompt must repeat {c.get('name')}'s identity tag word for word")
        for name, p in (("image_prompt", ip), ("video_prompt", vp)):
            for rx, why in ((BOOSTERS, "quality boosters"), (TOOLS, "other tool or model names"), (DURATION, "ratio, resolution or duration text"), (TIMESTAMP, "timestamps"), (LABEL, "labelled fields"), (BULLET, "bullet or numbered lists")):
                if rx.search(p):
                    out.append(f"{w}: {name} contains {why}")
        if NEGATIVE.search(vp):
            out.append(f"{w}: video_prompt uses a negative list; describe the wanted end state instead")
        fvp = full_video_prompt(sc)
        if dialogue_words(fvp) > MAX_DIALOGUE_WORDS:
            out.append(f"{w}: video_prompt plus narration has {dialogue_words(fvp)} spoken words, at most {MAX_DIALOGUE_WORDS} per 10 s clip")
        if sc.get("narration") is not None and words(sc.get("narration", "")) < 8:
            out.append(f"{w}: narration is too short to fill a 10 s clip (8-20 words)")
        if '"' not in fvp and "“" not in fvp and not re.search(r"no one speaks", fvp, re.I):
            out.append(f"{w}: video_prompt must have quoted dialogue or say 'No one speaks; only ...'")
        if i < len(scenes) and sc.get("transition") not in TRANSITIONS:
            out.append(f"{w}: transition into the next scene must be one of {', '.join(TRANSITIONS)}")
    if job.get("channel") not in (None, "main", "storybook"):
        out.append("channel must be main (CuriousLoop explainers) or storybook (StorySutra stories)")
    if job.get("privacy") not in (None, "private", "public"):
        out.append("privacy must be private or public")
    if job.get("kind") not in (None, "story", "explainer"):
        out.append("kind must be story (StorySutra) or explainer (CuriousLoop educational video)")
    if job.get("kind") == "explainer":
        rs = job.get("research") or {}
        if not (rs.get("lesson") or "").strip():
            out.append("an explainer needs research.lesson (the one thing the viewer learns; for a wisdom slot the lesson to carry into life)")
        claims = rs.get("claims") or []
        if not claims:
            out.append("an explainer needs research.claims: each {text, status VERIFIED|PARTIALLY VERIFIED|UNVERIFIED, sources [urls]} (CLAUDE.md rule 4)")
        for c in claims:
            if c.get("status") not in ("VERIFIED", "PARTIALLY VERIFIED", "UNVERIFIED", "FICTIONAL ASSUMPTION"):
                out.append(f"research claim {c.get('text', '')[:40]!r} needs a status (VERIFIED, PARTIALLY VERIFIED, UNVERIFIED or FICTIONAL ASSUMPTION)")
        if job.get("channel") not in (None, "main"):
            out.append("explainers go to the main channel (CuriousLoop): set channel to main")
    up = job.get("upload")
    if up is not None:
        if not (up.get("title") or "").strip() or len(up["title"]) > 65:
            out.append("upload.title is required and at most 65 characters")
        if not 5 <= len(up.get("tags") or []) <= 8:
            out.append("upload.tags needs 5-8 tags")
        if not (up.get("description") or "").strip():
            out.append("upload.description is required (the lesson, and that it is a fictional story made with AI)")
    if job.get("music") not in (None, False, "") and job.get("music") not in ("calm", "upbeat", "dramatic", "inspiring", "mysterious"):
        out.append("music must be false (no background music) or a mood: calm, upbeat, dramatic, inspiring or mysterious (default: calm for stories, inspiring for explainers)")
    return out


def summary(job: dict) -> str:
    rows = [f"{job.get('title')} | {job.get('ratio')} | {job.get('length')} s | {len(job.get('scenes') or [])} scene(s)"]
    for i, sc in enumerate(job.get("scenes") or [], 1):
        rows.append(f"  scene {i}: image {words(sc.get('image_prompt', ''))} w, video {words(sc.get('video_prompt', ''))} w, transition {sc.get('transition', '-')}")
    return "\n".join(rows)
