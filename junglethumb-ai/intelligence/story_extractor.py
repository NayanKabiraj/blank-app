"""Reads the documentary and keeps only what it says. Works without any language model: sentences are sorted by word lists (English and Hindi), and every idea later points back to its sentence.
A line that starts with "Picture:" describes what is shown while the sentence above it is spoken; those lines are the best source for picture ideas."""
import re

ANIMALS = {"leopard": "तेंदु", "tigress": "बाघिन", "tiger": "बाघ", "lion": "शेर", "elephant": "हाथी", "bear": "भालू", "wolf": "भेड़िय", "crocodile": "मगरमच्छ", "snake": "साँप", "deer": "हिरन",
           "goat": "बकरी|बकरिय", "sheep": "भेड़", "buffalo": "भैंस", "monkey": "बंदर|लंगूर", "dog": "कुत्त", "vulture": "गिद्ध", "boar": "सूअर"}
CUES = {
    "attack": r"attack|kill|pounce|seiz|drag|charge|मार डाल|मारे|मौत|हमला|झपट|उठा लिया",
    "encounter": r"\b(man|men|woman|hunter|villager|boy|crowd|pilgrim|him|sadhu)s?\b|शिकारी|आदमी|लोग|औरत|कॉर्बेट|उनके|साधु|यात्री",
    "hidden": r"dark|night|shadow|hid|bush|silhouette|fog|watch|doorway|moon|अँधेर|रात|छिप|परछाईं|झाड़|दुबक|चाँद",
    "scale": r"valley|river|mountain|bridge|ridge|gorge|cliff|landscape|पहाड़|नदी|घाटी|पुल|अलकनंदा",
    "aftermath": r"print|track|claw|scratch|empty|blood|trail|missing|scattered|hair|door stands|blanket|निशान|खरोंच|ख़ाली|ग़ायब|बिखर|बाल|कंबल",
    "tension": r"suddenly|silence|wait|storm|followed|behind|underneath|below him|अचानक|सन्नाट|इंतज़ार|तूफ़ान|पीछे|नीचे|साँस",
    "history": r"\b1[6-9]\d\d\b|उन्नीस सौ|century|शताब्दी|साल",
}
PEOPLE = r"\b(man|men|woman|women|hunter|villagers?|boys?|crowd|pilgrims?|sadhu|trader|officers?)\b"


def clean(md: str) -> str:
    md = re.sub(r"```.*?```", " ", md, flags=re.S)
    md = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return re.sub(r"[*_`>|]+", "", md)


def parse(md: str) -> list[dict]:
    """[{text, picture}] in story order. Headings are skipped."""
    out = []
    for raw in clean(md).splitlines():
        s = raw.strip().lstrip("-• ").strip()
        if not s or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"(?i)(picture|visual|shot|image)\s*:\s*(.+)", s)
        if m and out:
            out[-1]["pictures"].append(m[2].strip())
        elif m:
            out.append({"text": "", "pictures": [m[2].strip()]})
        else:
            out += [{"text": t.strip(), "pictures": []} for t in re.findall(r"[^.!?।]+[.!?।]+|[^.!?।]+$", s) if len(t.strip()) > 3]
    return out


def extract(title: str, script: str, animal: str = "", location: str = "", background: str = "") -> dict:
    parts = parse((background + "\n" if background else "") + script)
    if not parts:
        raise ValueError("the script holds no readable sentence")
    text = " ".join(p["text"] + " " + " ".join(p["pictures"]) for p in parts)
    low = (title + " " + text).lower()
    count = {a: len(re.findall(rf"\b{a}s?\b", low)) + len(re.findall(hi, low)) for a, hi in ANIMALS.items()}
    main = animal.lower().strip() or max(count, key=count.get)
    if not animal and not count[main]:
        raise ValueError("no animal is named: give one with --animal")
    if count.get(main, 0) == 0 and main not in low:
        raise ValueError(f"the script never mentions a {main}")
    hits = {k: [] for k in CUES}
    for i, p in enumerate(parts):
        for s, pic in [(p["text"], False)] + [(q, True) for q in p["pictures"]]:
            for k, r in CUES.items():
                n = len(re.findall(r, s.lower()))
                if n:
                    hits[k].append({"n": n + .5 * pic + (.5 if main in s.lower() else 0), "text": s, "picture": pic, "line": i})
    best = {k: [h for h in sorted(v, key=lambda h: -h["n"])[:12]] for k, v in hits.items()}
    pics = [q for p in parts for q in p["pictures"]]
    both = [q for q in pics if re.search(rf"\b{main}\b", q.lower()) and re.search(PEOPLE, q.lower())]
    both += [p["text"] for p in parts if re.search(rf"\b{main}\b|{ANIMALS.get(main, main)}", p["text"].lower()) and re.search(CUES["encounter"], p["text"].lower())]
    questions = [p["text"] for p in parts if p["text"].endswith("?")]
    first = lambda k: best[k][0]["text"] if best[k] else None
    return {"title": title, "animal": main, "secondary": [a for a, n in sorted(count.items(), key=lambda x: -x[1]) if n and a != main][:4], "location": location or "not stated",
            "conflict": first("attack"), "mystery": questions[0] if questions else first("hidden"), "question": questions[0] if questions else None, "history": first("history"), "tension": first("tension"),
            "years": sorted(set(re.findall(r"\b1[6-9]\d\d\b", low))), "visual": both[0] if both else first("scale") or parts[0]["text"], "encounters": both[:12],
            "evidence": {k: [h["text"] for h in v] for k, v in best.items()}, "pictures": pics, "text": text, "lines": len(parts)}
