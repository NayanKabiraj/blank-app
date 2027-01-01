"""Prompts for the picture models, and headlines of two to five words that claim only what the script says."""
import re

LOOK = "cinematic wildlife documentary, realistic natural anatomy, deep forest greens, earthy colours, atmospheric fog, strong depth, detailed fur"
NEGATIVE = "text, watermark, logo, letters, blood, gore, wound, dead animal, extra legs, extra head, deformed anatomy, cartoon, toy, 3d render, blurry, low resolution, frame, border, cage, collar"
HI = {"leopard": "तेंदुआ", "tiger": "बाघ", "tigress": "बाघिन", "lion": "शेर", "elephant": "हाथी", "bear": "भालू", "wolf": "भेड़िया", "crocodile": "मगरमच्छ"}
# what the script must contain | English | Hindi | concepts it suits | what the picture must show for these words (the best fitting headline is chosen once the picture is known)
RULES = [
    (r"evil spirit|demon|दुष्ट आत्मा", "BEAST OR SPIRIT", "{h} या आत्मा", "1 4", "a dark eerie animal in fog"),
    (r"man-?eat|आदमख़ोर", "THE MAN-EATER", "आदमख़ोर", "1 2", "a dangerous big cat"),
    (r"followed (him|them|her)|behind him|उनके पीछे|पीछे चल", "HE WAS FOLLOWED", "वह पीछे था", "3 4", "an animal behind a walking man"),
    (r"(beneath|underneath|under|below) (him|the (stack|hunter))|ठीक (उन|उस)के नीचे", "RIGHT BELOW HIM", "ठीक नीचे", "3", "a man sitting high on straw and an animal under him"),
    (r"doors? .*(shut|close)|दरवाज़ा बंद", "SHUT THE DOOR", "दरवाज़ा बंद करो", "4 5 1", "a door of a house"),
    (r"(paw|foot) ?prints?|pug-?marks?|पंजों के निशान", "IT WAS HERE", "वह यहाँ था", "5", "animal tracks in the dust"),
    (r"claw marks|claw scratches|खरोंच", "LOOK AT THE DOOR", "यह किसने किया", "5", "an old damaged wooden door with scratches"),
    (r"blanket.*empty|empty.*blanket|कंबल ख़ाली", "ONE IS MISSING", "एक ग़ायब था", "5", "men sitting around an empty blanket"),
    (r"bridge|पुल", "NIGHT ON THE BRIDGE", "पुल पर रात", "2 4 1", "an animal on a bridge"),
    (r"on the (slate |stone )?roof|छत पर", "ON THE ROOF", "छत पर कौन", "2 4 1", "an animal on a roof"),
    (r"crowd|पाँच सौ लोग", "STRAIGHT THROUGH THEM", "सबके बीच से", "3", "an animal between crowds of people"),
    (r"storm|तूफ़ान", "THE STORM NIGHT", "तूफ़ान की रात", "2 3", "rain and storm at night"),
    (r"night|रात", "THE NIGHT HUNTER", "रात का शिकारी", "1 2 4", "a big cat outside"),
    (r"night|रात", "EYES IN THE DARK", "अँधेरे में आँखें", "4 1", "the glowing eyes of an animal in the dark"),
]


def headlines(story: dict, concept: int, lang: str) -> list[tuple[str, str]]:
    """[(headline, what the picture must show)]"""
    t, out, a = story["text"].lower(), [], story["animal"]
    for need, en, hi, fits, show in RULES:
        if str(concept) in fits.split() and re.search(need, t):
            out.append((hi.format(h=HI.get(a, a)) if lang == "hi" else en, show))
    place = story["location"].split(",")[0]
    if place != "not stated":
        out.append((f"{a} of {place}".upper() if lang == "en" else HI.get(a, a), f"a {a} in a landscape"))
    out.append((f"THE {a}".upper() if lang == "en" else HI.get(a, a), f"a {a}"))
    return list({h: (h, s) for h, s in reversed(out) if len(h.split()) <= 5}.values())[::-1]


def picture_prompt(what: str, camera: str, light: str, place: str) -> str:
    return f"{what.rstrip('. ')}. {camera}. {light}. Setting: {place}. {LOOK}."
