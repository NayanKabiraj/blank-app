"""Cut of the full film: each narration line plays over its own shots, every clip once and forwards. TRIM = usable part of a clip (start, end); clips not listed use 0-8."""
import json
from pathlib import Path
D = Path(__file__).parent; N = json.loads((D / "narration.json").read_text()); V = json.loads((D / "durations.json").read_text())
TRIM = json.loads((D / "trim.json").read_text()) if (D / "trim.json").exists() else {}
LEAD = {"L01": 1.6, "L04": 1.6, "L09": 1.0, "L11": .6, "L12": 1.2, "L18": 1.4, "L21": 1.6, "L25": 1.4, "L27": 1.6, "L28": 1.2, "L32": 1.4, "L36": 1.4, "L42": 1.0, "L46": 1.8, "L48": 1.2}
TAIL = {"L03": 2.2, "L08": 2.0, "L10": 1.4, "L16": 3.0, "L19": 2.6, "L20": 2.4, "L23": 1.6, "L27": 3.0, "L28": 1.6, "L30": 1.6, "L35": 2.4, "L41": 2.8, "L43": 1.6, "L44": 3.0, "L45": 4.0, "L47": 2.2, "L48": 4.0}
ZOOM = {"130": {"zoom": 1.32, "zx": .85, "zy": 1}, "066b": {"zoom": 1.4, "zx": 1, "zy": .4}, "104": {"zoom": 1.6, "zx": .2, "zy": .35}, "050": {"zoom": 1.55, "zx": .56, "zy": .95}}           # moves in on the thing the line is about
HUSH = set()                                                 # clip sound is muted, so the music plays through: a stop would be dead silence
W, G, Y = (250, 240, 214), (170, 176, 160), (240, 176, 60)
card = lambda i, d, *r: {"scene_id": i, "act": "card", "lead_s": 0, "voice_s": None, "music_off_from": None, "shots": [{"duration_s": d, "card": r}]}
out, pos, short = [], 0.0, []
for l, v in zip(N["lines"], V):
    i, lead = l["id"], LEAD.get(i := l["id"], .5); need = lead + v + TAIL.get(i, .9)
    rng = [TRIM.get(s, [0, 8.0]) for s in l["shots"]]; have = [b - a for a, b in rng]
    if need > sum(have): short.append((i, round(need - sum(have), 1))); need = max(lead + v + .1, sum(have)); assert need <= sum(have) + .01, f"{i} needs {need:.1f} s, clips give {sum(have):.1f}"
    d, left = [0] * len(have), need                          # share the time evenly, a short clip gives its share to the others
    todo = sorted(range(len(have)), key=lambda k: have[k])
    for n, k in enumerate(todo): d[k] = min(have[k], left / (len(todo) - n)); left -= d[k]
    out.append({"scene_id": i, "act": "paint", "lead_s": lead, "voice_from": round(pos, 3), "voice_s": v, "music_off_from": round(lead + v, 2) if i in HUSH else None,
                "shots": [{"clip": f"ChukaF_{s}", "in": r[0], "duration_s": round(x, 3), **ZOOM.get(s, {})} for s, r, x in zip(l["shots"], rng, d)]})
    pos += v
    if i == "L03": out.append(card("T", 4.0, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y)))
out.append(card("E", 8.0, (400, "क्या आप वह गोली चलाते?", 130, W), (560, "अपना जवाब लिखिए, और अगली कहानी के लिए साथ बने रहिए", 60, Y), (820, "जिम कॉर्बेट की किताब पर आधारित, हमारे अपने शब्दों में", 44, G), (890, "चित्र और आवाज़ एआई से बने हैं। कुछ दृश्य नाटकीय हैं।", 44, G)))
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": out}, ensure_ascii=False, indent=1))
S = [x for s in out for x in s["shots"]]; t = sum(x["duration_s"] for x in S)
print(f"{t / 60:.1f} min, {len(S)} shots, average {t / len(S):.1f} s, silence {1 - sum(V) / t:.0%}, little air at", short)
CH = {"L01": "दस फ़ुट नीचे सोता बाघ", "L04": "हल वाला आदमी", "L09": "गुड़ की बोरी", "L12": "थाक का दिन", "L18": "दो भाई और लाल टोपी", "L21": "कॉर्बेट घाटी में", "L24": "जामुन के पेड़ पर रात", "L28": "नाले की गुर्राहट", "L32": "बाघिन और दो शावक", "L36": "झुका हुआ पेड़", "L42": "एक मुश्किल फ़ैसला", "L46": "अगली सुबह"}
M = json.loads((D / "meta.json").read_text())             # what shorts/docfilm.py publish needs: one beat per scene, so the chapters carry the real times
TX = {l["id"]: l["text"] for l in N["lines"]}
M |= {"beats": [({"chapter": CH[s["scene_id"]]} if s["scene_id"] in CH else {}) | ({"text": TX[s["scene_id"]], "voice": [s["lead_s"], s["voice_s"]]} if s["scene_id"] in TX else {}) for s in out], "durations": [round(sum(x["duration_s"] for x in s["shots"]), 3) for s in out]}
(D / "film.json").write_text(json.dumps(M, ensure_ascii=False, indent=1))
