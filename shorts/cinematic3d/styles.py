"""Visual identity per topic. Pure Python (no Blender), so the director and the tests run anywhere.

`pick_style(topic, niche, texts)` chooses the family; `compose_look(...)` adds the per-video variation (camera grammar, layout, palette, transitions) from a seed and the ledger of what was
used before, so two videos never share the same composition. Nothing here draws: `blender/scenes.py` builds the 3D set for each family."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

FAMILIES: dict[str, dict] = {
    "space": {
        "label": "volumetric space, cinematic camera travel",
        "keywords": r"space|planet|star|galaxy|moon|sun|orbit|earth|universe|black hole|asteroid|rocket|solar|comet|tide|season|eclipse|telescope|cosmos",
        "niches": ["Space & Universe"],
        "palettes": [("#02030a", "#5aa9ff", "#ffb347"), ("#05010f", "#a678ff", "#ff6b9a"), ("#010a0f", "#3de0c5", "#ffd36b")],
        "lighting": "sun_rim",
        "cameras": ["orbit_dolly", "crane_down", "push_in_rack", "parallax_slide"],
        "transitions": ["fadeblack", "circleopen", "zoomin", "dissolve", "wipeleft"],
        "fx": ["stars", "dust", "glow"],
    },
    "science": {
        "label": "animated 3D models and visual demonstrations",
        "keywords": r"science|atom|molecule|cell|brain|body|heart|dna|chemical|reaction|energy|force|gravity|light|sound|wave|electric|magnet|physics|biology|chemistry|memory|sleep|dream",
        "niches": ["Science Explained", "Human Body", "Brain & Psychology"],
        "palettes": [("#0b1220", "#4cc9f0", "#f72585"), ("#0d1b1a", "#7cff6b", "#ffd166"), ("#150d26", "#c77dff", "#48cae4")],
        "lighting": "studio_three_point",
        "cameras": ["orbit_dolly", "push_in_rack", "parallax_slide", "crane_down"],
        "transitions": ["dissolve", "wipeleft", "slideup", "circleopen", "fadewhite"],
        "fx": ["particles", "glow", "dust"],
    },
    "history": {
        "label": "atmospheric environments and cinematic reconstruction",
        "keywords": r"history|ancient|empire|king|war|ruin|temple|pyramid|dynasty|medieval|colonial|civilization|archaeolog|monsoon trade|trade route|century|era",
        "niches": ["History Explained", "Indian Heritage"],
        "palettes": [("#1a0f08", "#ffb86b", "#7a3b1d"), ("#0f1418", "#d9c7a0", "#b5472a"), ("#120d0a", "#f4a261", "#2a9d8f")],
        "lighting": "golden_hour_fog",
        "cameras": ["crane_down", "orbit_dolly", "parallax_slide", "push_in_rack"],
        "transitions": ["fadeblack", "dissolve", "wiperight", "fadegrays"],
        "fx": ["dust", "fog", "embers"],
    },
    "technology": {
        "label": "futuristic motion graphics and 3D objects",
        "keywords": r"tech|computer|chip|ai |network|internet|wifi|gps|satellite|robot|phone|digital|data|code|software|battery|engine|machine|upi|qr|cloud|signal",
        "niches": ["How Tech Works", "AI Explained", "Technology", "Engineering Marvels", "How It's Made"],
        "palettes": [("#05070f", "#00e5ff", "#ff2e93"), ("#060a14", "#7cff00", "#00b3ff"), ("#0a0614", "#ff9f1c", "#2ec4b6")],
        "lighting": "neon_edge",
        "cameras": ["push_in_rack", "parallax_slide", "orbit_dolly", "crane_down"],
        "transitions": ["wipeleft", "slideup", "pixelize", "zoomin", "circleopen"],
        "fx": ["grid", "particles", "glow"],
    },
    "math": {
        "label": "animated geometry, equations and proofs you can see",
        "keywords": r"math|geometry|theorem|triangle|algebra|equation|fraction|prime|number|angle|pythagoras|calculus|probability|statistic|percent|average|graph|infinity|pi\b|square|circle|proof",
        "niches": ["Maths Explained", "Mathematics", "Mathematics and Statistics"],
        "palettes": [("#06161c", "#4dd0e1", "#ffd54f"), ("#0a1a14", "#69f0ae", "#ffab40"), ("#120b1f", "#b388ff", "#ffe082")],
        "lighting": "studio_three_point",
        "cameras": ["orbit_dolly", "push_in_rack", "parallax_slide", "crane_down"],
        "transitions": ["dissolve", "slideup", "wipeleft", "circleopen"],
        "fx": ["dust", "glow"],
    },
    "society": {
        "label": "maps, markets, institutions and everyday systems",
        "keywords": r"econom|money|inflation|market|bank|tax|trade|business|startup|law|right|constitution|government|civic|vote|city|country|geograph|map|border|language|word|culture|music|art|book|career|skill|architecture|building|bridge|plane|aviation|transport|religion|philosoph",
        "niches": ["Economics", "Civics", "Geography", "Culture", "Careers", "Language", "Architecture", "Aviation"],
        "palettes": [("#0e1118", "#7aa2ff", "#ffcf5c"), ("#14110d", "#e8b66b", "#6bb3a0"), ("#0b1214", "#5fd0c0", "#ff8f6b")],
        "lighting": "soft_daylight",
        "cameras": ["parallax_slide", "crane_down", "orbit_dolly", "push_in_rack"],
        "transitions": ["dissolve", "wipeleft", "slideup", "fadewhite"],
        "fx": ["dust", "glow"],
    },
    "myth": {
        "label": "visual comparisons, demonstrations and transformations",
        "keywords": r"myth|really|truth|wrong|false|true or|misconception|busted|actually|do we|does the|is it true|fact or",
        "niches": ["Myth Busters"],
        "palettes": [("#0d0d12", "#ff4d4d", "#4dff88"), ("#101018", "#ffd84d", "#4da6ff"), ("#0f0a12", "#ff7a59", "#59ffd1")],
        "lighting": "split_stage",
        "cameras": ["push_in_rack", "orbit_dolly", "parallax_slide", "crane_down"],
        "transitions": ["wipeleft", "wiperight", "slideup", "dissolve", "pixelize"],
        "fx": ["particles", "glow", "dust"],
    },
    "nature": {
        "label": "living landscapes and weather",
        "keywords": r"nature|animal|forest|ocean|sea|river|rain|weather|mountain|volcano|storm|tree|plant|bird|fish|wildlife|climate|desert|ice",
        "niches": ["Earth & Nature"],
        "palettes": [("#06130e", "#9ae66e", "#ffd166"), ("#07121c", "#5ec8ff", "#ffe29a"), ("#10130a", "#c5e063", "#ff8c42")],
        "lighting": "soft_daylight",
        "cameras": ["crane_down", "orbit_dolly", "parallax_slide", "push_in_rack"],
        "transitions": ["dissolve", "fadewhite", "wipeleft", "circleopen"],
        "fx": ["particles", "dust", "fog"],
    },
}
LAYOUTS = ["subject_center", "subject_left", "subject_right", "low_hero", "high_wide"]


def family_for_domain(domain: str) -> str | None:
    """The cinematic family of an educational domain id (shorts/edu/catalog.py), or None when unknown."""
    try:
        from shorts.edu import catalog
        return catalog.DOMAINS[domain]["family"]
    except Exception:  # noqa: BLE001
        return None


def pick_style(topic: str, niche: str = "", texts: list[str] | None = None) -> str:
    """The family for a video: the channel niche decides first, then the keywords of the topic and the narration (most hits wins; ties go to the order of FAMILIES)."""
    fam = family_for_domain(niche)            # a domain id (maths, civics ...) may be passed as the niche
    if fam in FAMILIES:
        return fam
    for name, f in FAMILIES.items():
        if niche in f["niches"]:
            return name
    blob = " ".join([topic, *(texts or [])]).lower()
    scores = {name: len(re.findall(f["keywords"], blob)) for name, f in FAMILIES.items()}
    best = max(scores.values())
    return next(n for n, s in scores.items() if s == best) if best else "science"


def _h(s: str) -> int:
    return int(hashlib.sha1(s.encode("utf-8")).hexdigest()[:10], 16)


def compose_look(topic: str, family: str, n_scenes: int, history: list[dict] | None = None, seed: int | None = None) -> dict:
    """The per-video look: palette, camera grammar for every scene (no two neighbours alike), layout per scene, transition sequence, effects, composition seed.
    Deterministic for (topic, seed); `history` (earlier looks) is used to keep the signature unique: the seed is advanced until it differs from every earlier look."""
    f = FAMILIES[family]
    used = {h.get("signature") for h in (history or [])}
    s = _h(topic) if seed is None else seed
    for attempt in range(200):
        r = _h(f"{topic}|{family}|{s + attempt}")
        pal = f["palettes"][r % len(f["palettes"])]
        cams, last = [], None
        for i in range(n_scenes):
            pool = [c for c in f["cameras"] if c != last]
            last = pool[(r >> (3 + i)) % len(pool)]
            cams.append(last)
        layouts, lastl = [], None
        for i in range(n_scenes):
            pool = [x for x in LAYOUTS if x != lastl]
            lastl = pool[(r >> (7 + i)) % len(pool)]
            layouts.append(lastl)
        trans = [f["transitions"][(r >> (5 + i)) % len(f["transitions"])] for i in range(max(0, n_scenes - 1))]
        sig = f"{family}|{pal[1]}|{'-'.join(cams)}|{'-'.join(layouts)}|{'-'.join(trans)}"
        if sig not in used:
            return {"family": family, "label": f["label"], "palette": {"bg": pal[0], "primary": pal[1], "accent": pal[2]}, "lighting": f["lighting"], "cameras": cams,
                    "layouts": layouts, "transitions": trans, "fx": f["fx"], "seed": (s + attempt) % 1_000_003, "signature": sig}
    raise RuntimeError("no unused look left for this family: widen the camera or layout lists")


def load_history(path: Path) -> list[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []


def remember(path: Path, topic: str, look: dict, keep: int = 400) -> None:
    hist = load_history(path)
    hist.append({"topic": topic, "signature": look["signature"], "family": look["family"]})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(hist[-keep:], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
