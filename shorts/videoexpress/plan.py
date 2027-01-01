"""Job schema, validation and prompt lint for the VideoExpress workflow (system prompt sections 0, 4, 5, 6 and 7)."""
from __future__ import annotations

import json
import re
from pathlib import Path

RATIOS = ("9:16", "16:9")                          # never 1:1 or other ratios (section 0)
LENGTHS = {10 * n: n for n in range(1, 61)}                 # seconds -> number of 10 s scenes (10 s is the longest clip the site makes); a documentary has 12-60 scenes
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


def outro_scene(job: dict) -> dict:  # noqa: D103
    """The automatic last clip (rule 8): the last scene's picture again, the characters wave goodbye and the narrator says the closing line. Disable with "outro": false."""
    last = job["scenes"][-1]
    if job.get("outro_video_prompt"):                                     # the job writes its own closing shot (e.g. hold on the characters instead of drifting away)
        return {"image_prompt": job.get("outro_image_prompt") or last["image_prompt"], "video_prompt": job["outro_video_prompt"], "narration": CLOSING_LINE}
    tags = [c["tag"] for c in job.get("characters", []) if c.get("name") != last.get("solo")] if job.get("kind") != "drama" else []
    if not tags:                                                         # a documentary: no characters, a slow push-in on the last picture
        st = (job.get("style") or "").strip()
        vid = ("The shot holds in the same place and light as the previous scene. Initially everything is calm and the light glows a little warmer. A moment later the camera begins a slow, gentle push-in toward the horizon. "
               "Then the movement eases to a stop on a quiet, beautiful final framing. Soft natural ambience and a gentle breeze fill the air." + (f" {st}" if st else ""))
        return {"image_prompt": last["image_prompt"], "video_prompt": vid, "narration": CLOSING_LINE}
    who = " and ".join(tags) if tags else "the characters"
    vid = (f"The shot holds in the same place and light as the previous scene. Initially {who}, turn toward the camera and wave goodbye with big warm smiles. "
           "A moment later they nod happily and the light glows a little warmer around them. Then everything settles into a calm, friendly final pose. "
           "The camera stays almost still and ends on the same framing with a soft golden glow. Gentle music-box chimes, a soft breeze and a warm hush fill the air.")
    return {"image_prompt": last["image_prompt"], "video_prompt": vid, "narration": CLOSING_LINE}


AMBIENT = "No one speaks; only the soft ambient sounds of the scene."
SHOT_TYPES = ("extreme close-up", "close-up", "close shot", "close two-shot", "medium close", "medium shot", "medium two-shot", "wide shot", "wide two-shot", "high-angle", "low-angle", "over-the-shoulder", "aerial", "top-down", "profile", "silhouette", "point-of-view")


def shot_type(image_prompt: str) -> str:
    head = " ".join(image_prompt.split()[:40]).lower()
    found = [(head.index(t), -len(t), t) for t in SHOT_TYPES if t in head]
    return min(found)[2] if found else "?"


def full_video_prompt(sc: dict, voice: str = "own") -> str:
    """The video prompt as submitted. voice "own" (default): the narration is spoken by the repository's own voice (Chatterbox) and mixed in afterwards, so the clip is asked for ambient sound only;
    voice "site": the narrator line is added to the prompt and the site speaks it (slow and short of the clip: not used since 8 Dec 2026)."""
    vp = (sc.get("video_prompt") or "").strip()
    nar = (sc.get("narration") or "").strip()
    if voice == "site" and nar:
        return f'{vp} A calm storyteller narrates in English, "{nar}"'
    if '"' not in vp and "no one speaks" not in vp.lower():
        vp = f"{vp} {AMBIENT}"
    return vp


def dialogue_words(prompt: str) -> int:
    return sum(words(q) for q in re.findall(r"[\"“]([^\"”]+)[\"”]", prompt))


PACE_WORDS = re.compile(r"\b(slowly|gradually|lingers?|pauses?|takes a moment|contemplates?|a long beat)\b", re.I)
DRAMA_PROMPT_WORDS = {"image": (80, 240), "video": (60, 190)}


def opening_problems(job: dict) -> list[str]:
    """StorySutra openings (owner, 16 Dec 2026, YouTube Studio: viewers swipe away in the first 2 s): the first narration line is the promise, the problem or the surprise."""
    first = ((job.get("scenes") or [{}])[0].get("narration") or "").strip()
    if job.get("channel") != "storybook" or job.get("kind") == "documentary" or not first:
        return []
    out = []
    if re.match(r"\s*(नमस्ते|नमस्कार|आज|आइए|आईये|स्वागत|एक बार|once upon|welcome|today|hello|hi\b)", first, re.I):
        out.append("the first narration line must open with the promise, the problem or the surprise, not a greeting, 'today we...' or 'once upon a time'")
    if "?" not in first[:140] and "!" not in first[:140]:
        out.append("the first narration line must be a question or a surprise (a ? or ! in its first words): the first 2 seconds decide whether Shorts viewers stay")
    return out


def validate_drama(job: dict) -> list[str]:
    """Mini drama (kind drama): 8-30 short shots of 4 s (no dialogue) or 5 s (one short line), 9:16, native sound from the site, no narrator and no music (the closing line aside).
    Rules follow the owner's Mini Drama playbook: hook first, one action per shot, at most one speaker and 8 words a line, a third of the shots silent, fixed character lines."""
    out: list[str] = []
    if not (job.get("title") or "").strip():
        out.append("title is required")
    if job.get("ratio") != "9:16":
        out.append("a mini drama is vertical: ratio must be 9:16")
    st = (job.get("style") or "").strip()
    if len(st.split()) < 8:
        out.append("a drama needs `style`: the style tag (8+ words) put at the start of every image and video prompt")
    chars = job.get("characters") or []
    if not 1 <= len(chars) <= 3:
        out.append("a drama needs one to three characters (name + fixed identity line, pasted word for word into every image prompt where they appear)")
    for i, c in enumerate(chars, 1):
        if not (c.get("name") and c.get("tag")) or len(c["tag"].split()) < 8:
            out.append(f"character {i} needs a name and an identity line of at least 8 words")
    scenes = job.get("scenes") or []
    lo = 4 if job.get("clips_only") else 8                       # clips-only Shorts (Rupkothar Rannaghor, 12 Dec 2026) may be 4-7 quick shots
    if not lo <= len(scenes) <= 30:
        out.append(f"a drama has {lo}-30 shots (length / 3), the job has {len(scenes)}")
    names = {c.get("name") for c in chars}
    silent = 0
    for i, sc in enumerate(scenes, 1):
        w = f"shot {i}"
        ip, vp = (sc.get("image_prompt") or "").strip(), (sc.get("video_prompt") or "").strip()
        line = (sc.get("line") or "").strip()
        if not ip or not vp:
            out.append(f"{w}: image_prompt and video_prompt are both required")
            continue
        if not DRAMA_PROMPT_WORDS["image"][0] <= words(ip) <= DRAMA_PROMPT_WORDS["image"][1]:
            out.append(f"{w}: image_prompt has {words(ip)} words, expected 80-240")
        if not DRAMA_PROMPT_WORDS["video"][0] <= words(vp) <= DRAMA_PROMPT_WORDS["video"][1]:
            out.append(f"{w}: video_prompt has {words(vp)} words, expected 60-190")
        if job.get("ambient"):                                   # satisfying ambient Short: no dialogue, clips of 4-10 s kept whole
            if line or not 4 <= (sc.get("seconds") or 0) <= 10:
                out.append(f"{w}: an ambient shot has no line and seconds from 4 to 10")
        elif sc.get("seconds") != (5 if line else 4):
            out.append(f"{w}: seconds must be 5 with a line of dialogue and 4 without")
        if st and (st not in ip or st not in vp):
            out.append(f"{w}: the style tag must appear word for word in the image prompt and the video prompt")
        if not vp.startswith(f"S{i:02d} —"):
            out.append(f"{w}: the video prompt must begin with the shot tag 'S{i:02d} —'")
        for nm in sc.get("cast") or []:
            c = next((c for c in chars if c.get("name") == nm), None)
            if not c:
                out.append(f"{w}: cast member {nm!r} is not in the characters")
            elif c["tag"] not in ip:
                out.append(f"{w}: the image prompt must repeat {nm}'s identity line word for word")
        if line:
            if words(line) > 8:
                out.append(f"{w}: the line has {words(line)} words, at most 8")
            if f'"{line}"' not in vp:
                out.append(f"{w}: the video prompt must contain the line in quotes: \"{line}\"")
            if sc.get("speaker") not in names or f"Only {sc.get('speaker')} speaks" not in vp:
                out.append(f"{w}: name one speaker from the characters and write 'Only <Name> speaks' in the video prompt")
        else:
            silent += 1
            if '"' in vp:
                out.append(f"{w}: a silent shot has no quoted dialogue")
        for name, pr in (("image_prompt", ip), ("video_prompt", vp)):
            for rx, why in ((BOOSTERS, "quality boosters"), (TOOLS, "other tool or model names"), (TIMESTAMP, "timestamps"), (BULLET, "bullet or numbered lists")):
                if rx.search(pr.replace("9:16", "")):         # the style tag itself says "vertical 9:16"
                    out.append(f"{w}: {name} contains {why}")
        if PACE_WORDS.search(vp) and not job.get("ambient"):
            out.append(f"{w}: the video prompt uses a slow word (slowly, gradually, lingers, pauses ...): drama shots are fast")
    if scenes and silent < len(scenes) * 0.2:
        out.append("about a third of the shots should be silent (action and sound effects): fewer than 20% are")
    types = [shot_type(sc.get("image_prompt") or "") for sc in scenes]
    if len(scenes) >= 4 and (len(set(types)) < 4 or max(types.count(t) for t in set(types)) > max(3, len(scenes) // 3)):
        out.append(f"the shots look alike: framings {types}; alternate at least 4 (close-up, medium shot, wide shot, extreme close-up, over-the-shoulder ...)")
    rs = job.get("research") or {}
    if not rs.get("claims") and job.get("facts", False):
        out.append("a drama with real-world facts needs research.claims with statuses (rule 4)")
    for c in rs.get("claims") or []:
        if c.get("status") not in ("VERIFIED", "PARTIALLY VERIFIED", "UNVERIFIED", "FICTIONAL ASSUMPTION"):
            out.append(f"research claim {c.get('text', '')[:40]!r} needs a status")
    if job.get("playlist"):                                      # the village series (rules 46, 47): contextual tags and hashtags (shorts/contextual.py)
        up = job.get("upload") or {}
        if len(job.get("context") or []) < 5:
            out.append("a series video needs `context`: 5+ phrases about THIS video (dish, ingredients, hacks, place, season) for its contextual tags")
        if not 3 <= len(up.get("hashtags") or []) <= 5:
            out.append("a series video needs 3-5 contextual upload.hashtags: run `python -m shorts.contextual apply job.json data/seo/latest.json`")
        if not 5 <= len(up.get("tags") or []) <= 8:
            out.append("upload.tags must be 5-8 contextual phrases (shorts/contextual.py)")
    if job.get("recipe"):                                        # a cooking ASMR Short (The Nostalgic Kitchen): the recipe is checked as strictly as a recipe video's
        from . import recipe as R
        out += [f"recipe: {p}" for p in R.validate_recipe(job["recipe"])]
        out += R.coverage_problems(job)
    up = job.get("upload")
    if up is not None:
        if not (up.get("title") or "").strip() or len(re.sub(r"\s#\S+", "", up["title"]).strip()) > 65:      # contextual hashtags at the end do not count
            out.append("upload.title is required and at most 65 characters")
        if not 5 <= len(up.get("tags") or []) <= 8:
            out.append("upload.tags needs 5-8 tags")
        if not (up.get("description") or "").strip():
            out.append("upload.description is required (the story is fiction made with AI)")
    out += opening_problems(job)
    return out


def validate(job: dict) -> list[str]:
    """Every problem found, as readable sentences. Empty = the job may be run."""
    if job.get("kind") == "tts":                       # VideoExpress Text to Speech (runner.tts_run)
        bad = [] if job.get("lines") else ["no lines"]
        return bad + [f"{x.get('name', '?')}: {len(x.get('text', ''))} characters (1-2400)" for x in job.get("lines", []) if not 0 < len(x.get("text", "")) <= 2400]
    if job.get("kind") in ("probe", "t2v"):            # a read-only look at the site (menus, libraries), or one text-to-video sample clip (shorts/videoexpress/runner.py t2v_probe)
        return []
    if job.get("kind") == "drama":
        return validate_drama(job)
    out: list[str] = []
    if not (job.get("title") or "").strip():
        out.append("title is required (used for the project and file names)")
    if job.get("ratio") not in RATIOS:
        out.append(f"ratio must be one of {', '.join(RATIOS)} (got {job.get('ratio')!r})")
    n = LENGTHS.get(job.get("length"))
    if n is None:
        out.append(f"length must be one of {', '.join(map(str, LENGTHS))} (seconds, 10 s per scene), got {job.get('length')!r}")
    chars = job.get("characters") or []
    doc = job.get("kind") == "documentary"
    if doc and chars:
        out.append("a documentary has no characters: its pictures are held together by the shared `style` sentence instead (remove `characters`)")
    if not doc and not 1 <= len(chars) <= 3:
        out.append("one to three characters are required (they differ from story to story; each is generated from its identity tag, no reference photo needed)")
    for i, c in enumerate(chars, 1):
        if not (c.get("name") and c.get("tag")):
            out.append(f"character {i} needs a name and a tag (the fixed identity tag repeated word for word in every prompt)")
        elif len(c["tag"].split()) < 8:
            out.append(f"character {i}: the identity tag is too thin; give species, colours, clothes or marks (at least 8 words)")
    voice = job.get("voice", "own")
    if voice not in ("own", "site"):
        out.append("voice must be own (default: the repository's own narrator voice mixed in) or site")
    if job.get("image_type") not in (None, "human", "2d", "3d", "photorealistic", "other"):
        out.append("image_type must be human, 2d, 3d, photorealistic or other (setting it turns Creative mode off, because Creative mode greys the image type out)")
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
        fvp = full_video_prompt(sc, voice)
        if voice == "site" and dialogue_words(fvp) > MAX_DIALOGUE_WORDS:
            out.append(f"{w}: video_prompt plus narration has {dialogue_words(fvp)} spoken words, at most {MAX_DIALOGUE_WORDS} per 10 s clip")
        nw = words(sc.get("narration") or "")
        if job.get("language") not in (None, "en"):
            nw = len((sc.get("narration") or "").split())       # \w splits Bengali and Devanagari words at their vowel signs: count spoken words by spaces
        if job.get("clips_only") and sc.get("narration") is not None and not 20 <= nw <= 30:
            out.append(f"{w}: narration has {nw} words; the Videosly narrator fits about 29 words into a 10 s clip: write 20-30 words")
        elif voice == "own" and not job.get("clips_only") and sc.get("narration") is not None and not 12 <= nw <= 19:
            out.append(f"{w}: narration has {nw} words; the narrator speaks about 2 words a second and the clip is at most 10 s: write 12-19 words so it fills the clip")
        if voice == "site" and sc.get("narration") is not None and nw < 8:
            out.append(f"{w}: narration is too short to fill a 10 s clip (8-20 words)")
        if '"' not in fvp and "“" not in fvp and not re.search(r"no one speaks", fvp, re.I):
            out.append(f"{w}: video_prompt must have quoted dialogue or say 'No one speaks; only ...'")
        if i < len(scenes) and sc.get("transition") not in TRANSITIONS:
            out.append(f"{w}: transition into the next scene must be one of {', '.join(TRANSITIONS)}")
    if len(scenes) >= 4:
        types = [shot_type((sc.get("image_prompt") or "")) for sc in scenes]
        if len(set(types)) < min(4, len(scenes)) or max(types.count(t) for t in set(types)) > max(2, len(scenes) // 3):
            out.append(f"the scenes look alike: shot types {types}; use at least 4 different ones (wide, medium, close-up, high-angle, low-angle, over-the-shoulder, aerial, silhouette ...) and no type on more than a third of the scenes, and change the place or the light between scenes (characters stay the same, the picture must not)")
    if job.get("channel") not in (None, "main", "storybook", "rupkotha"):
        out.append("channel must be main (CuriousLoop explainers), storybook (StorySutra stories) or rupkotha (Rupkothar Rannaghor)")
    if job.get("privacy") not in (None, "private", "public"):
        out.append("privacy must be private or public")
    if job.get("kind") not in (None, "story", "explainer", "recipe", "documentary", "drama"):
        out.append("kind must be story (StorySutra), explainer (CuriousLoop educational video), recipe (cooking video) or documentary (long-form, landscape)")
    for i, sc in enumerate(scenes, 1):
        if sc.get("label") is not None and not 1 <= len(sc["label"]) <= 140:
            out.append(f"scene {i}: label (the text shown on the picture) must be 1-140 characters")
    if doc:
        if job.get("ratio") not in ("16:9", "9:16"):
            out.append("a documentary is landscape 16:9 (long form) or vertical 9:16 (a Short of 6 scenes): ratio must be 16:9 or 9:16")
        elif len(scenes) < (12 if job.get("ratio") == "16:9" else 6):
            out.append("a landscape documentary needs at least 12 scenes (about 2 minutes); a vertical documentary Short needs 6")
        st = (job.get("style") or "").strip()
        if len(st.split()) < 8:
            out.append("a documentary needs `style`: one sentence (8+ words) describing the look, repeated word for word in every image and video prompt so the pictures match")
        else:
            for i, sc in enumerate(scenes, 1):
                if st not in (sc.get("image_prompt") or "") or st not in (sc.get("video_prompt") or ""):
                    out.append(f"scene {i}: the `style` sentence must appear word for word in the image prompt and the video prompt")
        if not any(sc.get("chapter") for sc in scenes):
            out.append("a documentary needs chapters: set `chapter` on the first scene of each chapter")
        if job.get("channel") not in (None, "main", "rupkotha", "storybook"):
            out.append("documentaries go to main (CuriousLoop), rupkotha (Bengali food history) or storybook (StorySutra Hindi history)")
        rs = job.get("research") or {}
        if not (rs.get("lesson") or "").strip() or not rs.get("claims"):
            out.append("a documentary needs research.lesson and research.claims (rule 4: statuses and sources)")
    for i, sc in enumerate(scenes, 1):
        if sc.get("source") is not None and not 1 <= len(sc["source"]) <= 70:
            out.append(f"scene {i}: source (the small credit line on the picture) must be 1-70 characters")
        if sc.get("chapter") is not None and not 1 <= len(sc["chapter"]) <= 60:
            out.append(f"scene {i}: chapter must be 1-60 characters")
    if job.get("kind") == "recipe":
        from . import recipe as R
        if not job.get("recipe"):
            out.append("a recipe video needs a `recipe` block (title, servings, prep_min, cook_min, ingredients with qty and unit, steps with heat and minutes)")
        else:
            out += [f"recipe: {p}" for p in R.validate_recipe(job["recipe"])]
            out += R.coverage_problems(job)
        if job.get("channel") not in (None, "main"):
            out.append("recipe videos go to the main channel (CuriousLoop): set channel to main")
        if not any(sc.get("label") for sc in scenes):
            out.append("a recipe video needs on-screen labels (scene `label`: quantities, heat, time) because the AI pictures cannot spell")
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
        if not (up.get("title") or "").strip() or len(re.sub(r"\s#\S+", "", up["title"]).strip()) > 65:      # contextual hashtags at the end do not count
            out.append("upload.title is required and at most 65 characters")
        if not 5 <= len(up.get("tags") or []) <= 8:
            out.append("upload.tags needs 5-8 tags")
        if not (up.get("description") or "").strip():
            out.append("upload.description is required (the lesson, and that it is a fictional story made with AI)")
    out += opening_problems(job)
    if job.get("music") not in (None, False, "") and job.get("music") not in ("calm", "upbeat", "dramatic", "inspiring", "mysterious"):
        out.append("music must be false (no background music) or a mood: calm, upbeat, dramatic, inspiring or mysterious (default: calm for stories, inspiring for explainers)")
    return out


def summary(job: dict) -> str:
    rows = [f"{job.get('title')} | {job.get('ratio')} | {job.get('length')} s | {len(job.get('scenes') or [])} scene(s)"]
    for i, sc in enumerate(job.get("scenes") or [], 1):
        rows.append(f"  scene {i}: image {words(sc.get('image_prompt', ''))} w, video {words(sc.get('video_prompt', ''))} w, transition {sc.get('transition', '-')}")
    return "\n".join(rows)
