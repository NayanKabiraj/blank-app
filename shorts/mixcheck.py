"""Keep the narration audible (owner, 15 Dec 2026: "the cooking sounds are overpowering the narration").

The narrator is recorded at full level, so everything under it has to stay quiet: the clips' own sound (fire, pan, birds) and Videosly's looping ambience.
    python3 -m shorts.mixcheck comp.json      # a composition {language, segments} or {composition: {...}}; exit 1 when a level is too high

Limits (per segment): clip volume <= 0.10, one looping sound <= 0.15, all sounds together <= 0.25; at most 2 sounds. Music stays 'none' on narrated Shorts.
"""
from __future__ import annotations

import json
import sys

CLIP_MAX = 0.10
SOUND_MAX = 0.15
SOUNDS_TOTAL_MAX = 0.25
SOUNDS_COUNT_MAX = 2


def problems(comp: dict) -> list[str]:
    segs = (comp.get("composition") or comp).get("segments") or []
    out = []
    for i, sg in enumerate(segs, 1):
        for im in sg.get("images", []):
            if isinstance(im, dict) and "media" in im and im.get("volume", 0) > CLIP_MAX:
                out.append(f"segment {i}: clip volume {im['volume']} is over {CLIP_MAX}: the clip's own sound would cover the narration")
        sounds = sg.get("sounds") or []
        total = 0.0
        for s in sounds:
            v = s.get("volume", 1.0)          # Videosly's default level is loud: always set it
            total += v
            if v > SOUND_MAX:
                out.append(f"segment {i}: sound '{s.get('sound')}' volume {v} is over {SOUND_MAX} (set it; the default is loud)")
        if total > SOUNDS_TOTAL_MAX:
            out.append(f"segment {i}: sounds add up to {total:.2f}, over {SOUNDS_TOTAL_MAX}")
        if len(sounds) > SOUNDS_COUNT_MAX:
            out.append(f"segment {i}: {len(sounds)} sounds, at most {SOUNDS_COUNT_MAX}")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(0)
    p = problems(json.load(open(sys.argv[1], encoding="utf-8")))
    print("\n".join(p) if p else "MIX OK: narration stays on top")
    raise SystemExit(1 if p else 0)
