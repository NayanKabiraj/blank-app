"""Prompts for the picture models, and headlines of two to five words that claim only what the script says."""
import re

LOOK = "cinematic wildlife documentary, realistic natural anatomy, deep forest greens, earthy colours, atmospheric fog, strong depth, detailed fur"
NEGATIVE = "text, watermark, logo, letters, blood, gore, wound, dead animal, extra legs, extra head, deformed anatomy, cartoon, toy, 3d render, blurry, low resolution, frame, border, cage, collar"
HI = {"leopard": "तेंदुआ", "tiger": "बाघ", "tigress": "बाघिन", "lion": "शेर", "elephant": "हाथी", "bear": "भालू", "wolf": "भेड़िया", "crocodile": "मगरमच्छ"}
# what the script must contain | English | Hindi | concepts it suits
RULES = [
    (r"evil spirit|demon|दुष्ट आत्मा", "BEAST OR SPIRIT", "{h} या आत्मा", "1 4"),
    (r"man-?eat|आदमख़ोर", "THE MAN-EATER", "आदमख़ोर", "1 2"),
    (r"followed (him|them|her)|behind him|उनके पीछे|पीछे चल", "HE WAS FOLLOWED", "वह पीछे था", "3 4"),
    (r"(beneath|underneath|under|below) (him|the (stack|hunter))|ठीक (उन|उस)के नीचे", "RIGHT BELOW HIM", "ठीक नीचे", "3"),
    (r"doors? .*(shut|close)|दरवाज़ा बंद", "SHUT THE DOOR", "दरवाज़ा बंद करो", "4 5"),
    (r"(paw|foot) ?prints?|pug-?marks?|पंजों के निशान", "IT WAS HERE", "वह यहाँ था", "5"),
    (r"claw marks|claw scratches|खरोंच", "LOOK AT THE DOOR", "यह किसने किया", "5"),
    (r"blanket.*empty|empty.*blanket|कंबल ख़ाली", "ONE IS MISSING", "एक ग़ायब था", "5"),
    (r"bridge|पुल", "NIGHT ON THE BRIDGE", "पुल पर रात", "2"),
    (r"on the (slate |stone )?roof|छत पर", "ON THE ROOF", "छत पर", "2 4"),
    (r"crowd|पाँच सौ लोग", "STRAIGHT THROUGH THEM", "सबके बीच से", "3"),
    (r"storm|तूफ़ान", "THE STORM NIGHT", "तूफ़ान की रात", "2 3"),
    (r"night|रात", "EYES IN THE DARK", "अँधेरे में आँखें", "4 1"),
]


def headlines(story: dict, concept: int, lang: str) -> list[str]:
    t, out = story["text"].lower(), []
    for need, en, hi, fits in RULES:
        if str(concept) in fits.split() and re.search(need, t):
            out.append(hi.format(h=HI.get(story["animal"], story["animal"])) if lang == "hi" else en)
    place = story["location"].split(",")[0]
    if place != "not stated":
        out.append(f"{story['animal']} of {place}".upper() if lang == "en" else HI.get(story["animal"], story["animal"]))
    out.append(f"THE {story['animal']}".upper() if lang == "en" else HI.get(story["animal"], story["animal"]))
    return list(dict.fromkeys(h for h in out if len(h.split()) <= 5))


def picture_prompt(what: str, camera: str, light: str, place: str) -> str:
    return f"{what.rstrip('. ')}. {camera}. {light}. Setting: {place}. {LOOK}."
