"""Builds a 2D stick-figure explainer job (10 scenes x 10 s, clips only) from compact scene specs, so the daily run writes the long prompts consistently.

Owner decision, 10 Dec 2026: from 11 Dec every explainer and story is a 2D stick-figure film. VideoExpress makes the clips (`clips_only`: 10 s each, no narration, no closing clip); the narration,
music and captions are added in Videosly (shorts/videoexpress/STICK_VIDEOSLY.md). Usage: write `specs` (one dict per scene, see `scene`), call `stick_job(...)`, validate with
`python3 -m shorts.videoexpress validate job.json`.
"""
from __future__ import annotations

LOOK = "A simple 2D stick-figure explainer drawing on a clean off-white paper background, thick black marker lines, flat accent colours, hand-drawn and cartoon-like,"
STY = "The whole film keeps the same simple 2D stick-figure marker drawing look on off-white paper."
NOMARK = "All cards, clocks and calendar squares are blank, with no letters, no numbers and no marks on them."
LIGHT = "in flat even drawing light"
END_TAIL = "All characters and props stay inside the central area of the frame."
TRANSITIONS = ["match_on_action", "camera_move_bridge", "time_or_place_jump", "match_on_action", "camera_move_bridge"]


def character(name: str, look: str) -> dict:
    """A stick-figure identity tag: 'Name, the simple stick figure with a round white head, thick black line limbs, <look> and two dot eyes' (repeat it word for word in every prompt)."""
    return {"name": name, "tag": f"{name}, the simple stick figure with a round white head, thick black line limbs, {look} and two dot eyes"}


def scene(shot, short, place, who, props, bg, a, b, c, end, sound, narration, label=None, light=LIGHT):
    """One scene. `shot` opens the image prompt ('a wide shot of', 'a high-angle shot looking down', 'a close-up of', 'a medium shot of', 'an over-the-shoulder shot from behind',
    'an extreme close-up of', 'a low-angle shot looking up'); `short` is the same shot named in the video prompt ('wide shot'); `who` = [(name, placement with {T} where the tag goes)];
    a/b/c = what happens first, a moment later, then (use {Name} where the tag goes); `end` = the camera's last move; `sound` = ambient sounds; `narration` = the line (kept for the Videosly script)."""
    return dict(shot=shot, short=short, place=place, light=light, who=who, props=props, bg=bg, a=a, b=b, c=c, end=end, sound=sound + " " + STY, narration=narration, label=label)


def build(chars: list[dict], specs: list[dict]) -> list[dict]:
    tags = {c["name"]: c["tag"] for c in chars}

    def fmt(s: str) -> str:
        for k, v in tags.items():
            s = s.replace("{" + k + "}", v)
        return s

    out = []
    for i, sp in enumerate(specs):
        placed = " ".join(pl.replace("{T}", tags[k]) for k, pl in sp["who"])
        img = f"{LOOK} {sp['shot']} {sp['place']}, {sp['light']}. {placed} {sp['props']} {sp['bg']} {END_TAIL}"
        vid = f"The {sp['short']} holds on that framing. Initially {fmt(sp['a'])} A moment later {fmt(sp['b'])} Then {fmt(sp['c'])} The camera {sp['end']}. {sp['sound']}"
        sc = {"image_prompt": fmt(img), "video_prompt": vid, "narration": sp["narration"]}
        if i < len(specs) - 1:
            sc["transition"] = TRANSITIONS[i % 5]
        if sp.get("label"):
            sc["label"] = sp["label"]
        present = [k for k, _ in sp["who"]]
        absent = [c["name"] for c in chars if c["name"] not in present]
        if absent:
            sc["solo"] = absent[0]
        out.append(sc)
    return out


def stick_job(title: str, kind: str, domain: str, topic: str, chars: list[dict], specs: list[dict], upload: dict, research: dict | None = None, notes: str = "", channel: str | None = None,
              privacy: str | None = None, clips_only: bool = True) -> dict:
    """The job dict: 9:16, 2D image type, `clips_only` (10 s clips for Videosly) and no closing clip (the closing line is the last Videosly segment). kind explainer needs `research`."""
    n = len(specs)
    job = {"title": title, "ratio": "9:16", "length": n * 10, "kind": kind, "channel": channel or ("storybook" if kind == "story" else "main"), "image_type": "2d",
           "clips_only": clips_only, "outro": not clips_only, "notes": notes, "upload": upload, "characters": chars}
    if kind != "story":
        job.update(domain=domain, topic=topic, research=research or {})
    if privacy:
        job["privacy"] = privacy
    job["scenes"] = build(chars, specs)
    return job
