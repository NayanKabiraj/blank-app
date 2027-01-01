"""Five directions per film. Each has its own camera, light, place for the animal and its own fact from the script."""
import re

from intelligence.prompt_generator import NEGATIVE, headlines, picture_prompt
from intelligence.story_extractor import PEOPLE

SPEC = [  # id, name, camera, light, subject size range (share of the picture), where the subject stands, text colour
    (1, "Predator close-up", "extreme close-up, eye level, long lens", "low key light with a warm rim on the fur, black jungle behind", (.22, .85), "right", "yellow"),
    (2, "Scale and danger", "very wide shot from far away, the animal small in an enormous landscape", "cold moonlight or dusk with fog in the valley", (.004, .13), "low third", "white"),
    (3, "The encounter", "medium wide side view, both in one frame", "directional story light between them", (.02, .5), "opposite sides", "orange"),
    (4, "Hidden in the jungle", "low angle through a dark foreground, half concealed", "deep shadow, back light, only outline and eyes", (.01, .4), "centre, covered", "red"),
    (5, "Aftermath mystery", "high angle on the evidence, nobody in the picture", "grey dawn light from the side", (0, .02), "no animal", "white"),
]


def first(items, *need, avoid=None):
    for s in items:
        if all(re.search(n, s.lower()) for n in need) and not (avoid and re.search(avoid, s.lower())):
            return s
    return None


def concepts(story: dict, cfg: dict, given: dict | None = None, pictures: dict | None = None) -> list[dict]:
    a, place, pics, ev = story["animal"], story["location"], story["pictures"], story["evidence"]
    given, pictures, out = given or {}, pictures or {}, []
    for i, name, camera, light, size, where, colour in SPEC:
        note = None
        if i == 1:
            fact = first(pics, rf"\b{a}\b", avoid=PEOPLE) or (ev["attack"] or [story["visual"]])[0]
            what = f"close portrait of a {a}, both eyes sharp, looking past the camera"
        elif i == 2:
            fact = first(pics, rf"\b{a}\b", r"bridge|valley|ridge|roof|mountain|river", avoid=PEOPLE) or (ev["scale"] or [story["visual"]])[0]
            what = fact if re.search(r"[a-z]{4}", fact) else f"a {a} small in a vast mountain valley"
        elif i == 3:
            fact = first(story["encounters"], r"[a-z]{4}") or (story["encounters"] or [None])[0]
            if fact:
                what = fact if re.search(r"[a-z]{4}", fact) else f"a {a} and a man in the same place, tense distance between them"
            else:                                            # never invent a meeting
                note, fact = "the script has no documented meeting, so the animal stands at the edge of its territory instead", story["visual"]
                what = f"a {a} at the edge of the forest looking at distant village lights"
        elif i == 4:
            fact = first(pics, rf"\b{a}\b", r"door|dark|fog|shadow|bush|moon|night", avoid=PEOPLE) or (ev["hidden"] or [story["visual"]])[0]
            what = fact if re.search(r"[a-z]{4}", fact) else f"a {a} half hidden behind dark leaves at night"
        else:
            fact = first(pics, r"print|claw|scratch|empty|blanket|stone|door|hair", avoid=rf"\b{a}\b (walk|stand|lie|run)") or (ev["aftermath"] or [None])[0]
            if not fact:
                note, fact = "the script names no trace, so the empty place itself is shown", (ev["scale"] or [story["visual"]])[0]
            what = fact if re.search(r"[a-z]{4}", fact) else "tracks of a big cat in soft earth on a forest path"
        what = pictures.get(i) or what                       # a picture described by a person wins; the fact it belongs to stays on record
        h = [(given[i], "")] if given.get(i) else headlines(story, i, cfg["language"])
        out.append({"concept": i, "animal": a, "name": name, "camera": camera, "light": light, "size": size, "where": where, "colour": colour, "what": what, "fact": fact, "note": note, "headlines": h,
                    "prompt": picture_prompt(what, camera, light, place), "negative": NEGATIVE + (", person, people" if i in (1, 2, 4, 5) else "") + (", animal" if i == 5 else "")})
    used = set()                                             # five different headlines
    for c in out:
        c["headline"] = next((h for h, _ in c["headlines"] if h not in used), c["headlines"][0][0])
        used.add(c["headline"])
    return out
