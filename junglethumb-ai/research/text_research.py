"""Which words belong on the thumbnail and in the title. Three honest sources:

1. titles and thumbnail words (OCR) of the other videos, weighted by how far each video ran ahead of this set or of its own channel
2. YouTube's own search suggestions (public, no key): what people really type
3. numbers and names from the script, so nothing is claimed that the film does not tell

Click-through rates of other channels are not public. 'Ran ahead' (views a day, views per subscriber) is the nearest thing anyone can see from outside, and it is called that.
"""
import re
import statistics as st

import requests

STOP = set("the a an of in and to for on with is was by from full video story part episode documentary hindi 4k hd का की के को से में पर ने और है था थे थी हैं ये वो यह वह एक कि तो भी ही नहीं क्या कैसे हुआ गया जो तक बाद".split())
HOOKS = {"number": r"\d", "question": r"\?|कौन|कैसे|क्यों|क्या|who|why|how", "deaths": r"मौत|जान|killed|deaths|kills", "man-eater": r"आदमख़?ोर|man.?eat", "hunter's name": r"corbett|कॉर्बेट|कार्बेट|anderson", "place": r"rudraprayag|champawat|kumaon|garhwal|रुद्रप्रयाग|चंपावत|कुमाऊ|गढ़वाल",
         "true story": r"true|real|सच्ची|असली", "fear word": r"ख़?ौफ़?|दहशत|आतंक|terror|horror|deadly"}
words = lambda s: [w for w in re.findall(r"[a-z]{3,}|[\u0900-\u0963]{2,}", s.lower().replace("\u093c", "")) if w not in STOP]


def strength(v: dict) -> float | None:
    """How far ahead a video ran: of its own channel's size when that is known, else of this set."""
    a, b = v.get("views_per_sub"), v.get("relative")
    return max(x for x in (a, b) if x is not None) if a is not None or b is not None else None


def suggest(seed: str, hl: str, get=requests.get) -> list[str]:
    try:
        r = get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": seed, "hl": hl, "gl": "IN"}, headers={"User-Agent": "Mozilla/5.0"}, timeout=12)
        return [s for s in r.json()[1] if isinstance(s, str)]
    except (requests.RequestException, ValueError, IndexError, KeyError):
        return []


def study(videos: list[dict], seeds: list[str], get=requests.get, hl: str = "hi") -> dict:
    known = [(v, strength(v)) for v in videos]
    known = sorted([(v, s) for v, s in known if s is not None], key=lambda x: -x[1])
    top, rest = known[:max(5, len(known) // 3)], known[max(5, len(known) // 3):]
    text = lambda v: f"{v['title']} {((v.get('features') or {}).get('text') or {}).get('text', '')}"
    share = lambda g, r: round(sum(bool(re.search(r, text(v).lower())) for v, _ in g) / len(g), 2) if g else None
    hooks = {k: {"ahead": share(top, r), "others": share(rest, r)} for k, r in HOOKS.items()}
    score = {}
    for v, s in known:
        for w in set(words(text(v))):
            score.setdefault(w, []).append(min(s, 50))
    terms = sorted(([w, len(x), round(st.median(x), 2)] for w, x in score.items() if len(x) >= 2), key=lambda t: -t[1] * min(t[2], 5))[:25]
    sug = {}
    for q in seeds:
        for i, s in enumerate(suggest(q, hl, get)):
            sug[s] = sug.get(s, 0) + 1 / (i + 1)
    n = [((v.get("features") or {}).get("text") or {}).get("words", 0) for v, _ in top]
    return {"hooks": hooks, "terms": terms, "searches": [s for s, _ in sorted(sug.items(), key=lambda x: -x[1])][:25], "words_on_thumbnail": st.median(n) if n else None,
            "ahead": [{"title": v["title"], "ahead": round(s, 1), "views": v["views"]} for v, s in top[:8]], "sample": len(known),
            "note": "ahead = views a day against this set, or views per subscriber; click-through rates of others are not public"}


def choose(story: dict, res: dict, lang: str, facts: dict | None = None) -> dict:
    """The words of the title stack for this film. facts (from the person, all optional): deaths, years, place, hunter, year, promise, small, a, b, tagline, english, chip."""
    from intelligence.prompt_generator import HI
    f, hi = facts or {}, lang == "hi"
    place = f.get("place") or (story["location"].split(",")[0] if story["location"] != "not stated" else "")
    animal = HI.get(story["animal"], story["animal"]) if hi else story["animal"].upper()
    eater = bool(re.search(r"आदमख़ोर|आदमखोर|man-?eat|deaths|killed", story["text"].lower()))
    deaths = f.get("deaths") or next((m[1] for m in re.finditer(r"\b(\d{2,4}) (?:deaths|people|मौतें|लोग)", story["text"])), None)
    phrase = next((s for s in res.get("searches", []) if s.isascii() and story["animal"] in s and (not place or place.lower() in s.lower()) and len(s) < 34), f"{'man-eating ' if eater else ''}{story['animal']}" + (f" of {place}" if place else ""))
    out = {"small": f"{place} का आदमख़ोर" if hi and eater else f"{place} का" if hi else f"THE MAN-EATER OF {place.upper()}" if eater and place else place.upper(),
           "a": f"{deaths} मौतें" if hi and deaths else "आदमख़ोर" if hi and eater else f"{deaths} DEAD" if deaths else animal, "b": (f"1 {animal}" if hi else f"ONE {animal}") if deaths else animal, "tagline": f.get("promise", ""),
           "english": phrase.upper() if hi else "", "chip": " | ".join(x for x in (f.get("hunter", ""), str(f.get("year", ""))) if x)}
    return {k: f[k] if k in f else v for k, v in out.items()}
