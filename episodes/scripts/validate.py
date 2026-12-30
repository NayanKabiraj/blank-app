"""Rule checks for an episode: python3 episodes/scripts/validate.py episodes/<slug> [target_seconds]"""
import json, re, sys
from pathlib import Path
RANGE = {"aerial": (4, 8), "wide tracking": (3, 6), "wide": (3, 8), "medium": (3, 5), "close-up": (2, 5), "extreme macro": (2.5, 5.3), "low-angle": (2, 8), "pov": (2, 8),
         "panel freeze": (1.5, 3), "split panel": (3, 5), "high-angle": (4, 8), "card": (3, 20), "impact": (1.5, 4), "comic panel": (2, 8), "group": (3, 6)}
COL = {"cold_open": "teal and orange", "act1": "golden hour"}
BAN = ["circle of life", "nature is brutal", "majestic creature"]


def main(ep, target=None):
    ep = Path(ep); F = json.loads((ep / "05_scenes.json").read_text()); S = F["scenes"]; bad = []
    chars = (ep / "02_characters.yaml").read_text(); seeds = re.findall(r'seed_prompt: "(.*?)"', chars)
    total = sum(s["duration_s"] for s in S)
    if target and abs(total - float(target)) > .05 * float(target): bad.append(f"runtime {total:.1f} s, target {target}")
    allsh = [(s, x) for s in S for x in s["shots"]]
    for s, x in allsh:
        a, b = RANGE[x["type"]]
        if not a <= x["duration_s"] <= b: bad.append(f"{s['scene_id']} {x['type']} {x['duration_s']} s outside {a}-{b}")
        p = x.get("image_prompt")
        if p and "tiger" in p.split("No person")[0].lower().split("colour plan")[0] and "Chuka tiger" in p and seeds[0] not in p: bad.append(f"{s['scene_id']} seed prompt missing")
        if p and not x.get("callback") and COL[s["act"]] not in p: bad.append(f"{s['scene_id']} colour plan")
    seen = {}
    for s, x in allsh:                                    # continuity (owner, 30 Dec 2026): no footage may be shown twice or run backwards
        if x.get("clip"):
            if x["in"] < seen.get(x["clip"], 0) - .05: bad.append(f"{s['scene_id']} {x['clip']} replays footage from {x['in']} s")
            seen[x["clip"]] = max(seen.get(x["clip"], 0), x["in"] + (0 if x.get("comic", {}).get("freeze") else x["duration_s"]))
    fr = sum(bool(x.get("comic", {}).get("freeze")) for _, x in allsh); sp = sum(bool(x.get("comic", {}).get("split")) for _, x in allsh)
    if fr > 8 or sp > 4: bad.append("comic layer over its limit")
    free = 1 - sum(s["voice_s"] for s in S) / total
    if free < .25: bad.append(f"narration-free {free:.0%}")
    script = (ep / "04_script.md").read_text()
    if "!" in script: bad.append("exclamation mark")
    bad += [f"banned: {b}" for b in BAN if b in script.lower()]
    print(f"{total:.1f} s, {len(allsh)} shots, {fr} freezes, {sp} split panels, {free:.0%} narration-free"); print("\n".join(bad) or "EPISODE OK"); return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
