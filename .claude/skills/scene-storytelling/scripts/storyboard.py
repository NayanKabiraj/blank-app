#!/usr/bin/env python3
"""storyboard.py "<narration>" [topic] [niche]: split a narration into beats with story roles, camera, layout, transition and the keyword to emphasise. Pure Python; uses shorts.cinematic3d.styles for the look."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from shorts.cinematic3d import styles  # noqa: E402

ROLE_CAMERA = {"hook": "push_in_rack", "setup": "parallax_slide", "escalation": "orbit_dolly", "reversal": "crane_down", "payoff": "push_in_rack", "share": "parallax_slide"}
REVERSAL = re.compile(r"\b(actually|but|not|isn't|aren't|never|wrong|myth|really)\b", re.I)
SHARE = re.compile(r"\b(send|share|tell|friend|subscribe)\b", re.I)


def split_beats(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?।])\s+", text.strip())
    return [p for p in parts if p]


def roles_for(beats: list[str]) -> list[str]:
    n = len(beats)
    out = []
    for i, b in enumerate(beats):
        if i == 0:
            r = "hook"
        elif SHARE.search(b) and i == n - 1:
            r = "share"
        elif REVERSAL.search(b):
            r = "reversal"
        elif i == n - 1:
            r = "payoff"
        elif i == 1:
            r = "setup"
        else:
            r = "escalation"
        out.append(r)
    if "payoff" not in out and n > 2:
        out[-1 if out[-1] != "share" else -2] = "payoff"
    return out


def keyword(beat: str) -> str:
    words = [w.strip(".,!?;:'\"") for w in beat.split()]
    words = [w for w in words if len(w) > 3]
    return max(words, key=len) if words else beat.split()[0]


def storyboard(text: str, topic: str = "", niche: str = "") -> list[dict]:
    beats = split_beats(text)
    family = styles.pick_style(topic or text[:60], niche, [text])
    look = styles.compose_look(topic or text[:60], family, len(beats), [], 1)
    out = []
    for i, (b, r) in enumerate(zip(beats, roles_for(beats))):
        cams = look["cameras"]
        out.append({"beat": i + 1, "role": r, "text": b, "emphasise": keyword(b), "suggested_camera": ROLE_CAMERA[r], "scene_camera": cams[i % len(cams)],
                    "layout": look["layouts"][i % len(look["layouts"])], "transition_in": "none" if i == 0 else look["transitions"][(i - 1) % len(look["transitions"])]})
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sb = storyboard(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3] if len(sys.argv) > 3 else "")
    print(json.dumps(sb, indent=2, ensure_ascii=False))
