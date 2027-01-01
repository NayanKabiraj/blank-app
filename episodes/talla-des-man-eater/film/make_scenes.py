"""Cut of the full film: each narration line plays over its own shots, every clip once and forwards. TRIM = usable part of a clip (start, end); clips not listed use 0-8."""
import json
from pathlib import Path
D = Path(__file__).parent; N = json.loads((D / "narration.json").read_text()); V = json.loads((D / "durations.json").read_text())
TRIM = json.loads((D / "trim.json").read_text()) if (D / "trim.json").exists() else {}
LEAD = {"L01": .6, "L04": .6, "L08": .6, "L13": .8, "L18": .7, "L20": .8, "L22": .6, "L26": 1.2, "L30": .8, "L33": .8, "L34": .8, "L36": .8, "L39": .8, "L41": 1.0, "L43": 1.0, "L47": .8, "L48": 1.2, "L50": .7, "L52": 1.0, "L54": .8, "L56": 1.2, "L58": 1.6, "L60": .8}
TAIL = {"L01": 1.2, "L03": .7, "L13": 1.8, "L20": 1.8, "L23": 2.0, "L25": 1.4, "L28": 1.8, "L29": 1.0, "L37": 2.0, "L40": 1.2, "L42": 1.8, "L45": 1.2, "L47": 1.8, "L49": 1.2, "L53": 1.6, "L55": 1.4, "L56": 2.2, "L57": 3.6, "L58": 1.4, "L59": 1.4, "L61": 3.0}
ZOOM = {}                                                    # moves in on the thing the line is about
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
                "shots": [{"clip": f"TallaF_{s}", "in": r[0], "duration_s": round(x, 3), **ZOOM.get(s, {})} for s, r, x in zip(l["shots"], rng, d)]})
    pos += v
    if i == "L03": out.append({"scene_id": "T", "act": "paint", "lead_s": 0, "voice_s": None, "music_off_from": None, "shots": [{"clip": "TallaF_015", "in": 2.2, "duration_s": 3.4, "title": [(500, "तल्ला देस का आदमख़ोर", 150, (255, 214, 10)), (650, "SHADOWS OF THE JUNGLE", 54, W)]}]})
out.append(card("E", 8.0, (400, "क्या आप अकेले उसके पीछे जाते?", 130, W), (560, "अपना जवाब लिखिए, और अगली कहानी के लिए साथ बने रहिए", 60, Y), (820, "जिम कॉर्बेट की किताब पर आधारित, हमारे अपने शब्दों में", 44, G), (890, "चित्र और आवाज़ एआई से बने हैं। कुछ दृश्य नाटकीय हैं।", 44, G)))
Q = json.loads((D / "score.json").read_text()) if (D / "score.json").exists() else None; SCORE = {"score": Q["cues"], "score_source": Q["source"], "duck_db": Q["duck_db"]} if Q else {}     # the film score: one cue per story beat
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, **SCORE, "scenes": out}, ensure_ascii=False, indent=1))
S = [x for s in out for x in s["shots"]]; t = sum(x["duration_s"] for x in S)
print(f"{t / 60:.1f} min, {len(S)} shots, average {t / len(S):.1f} s, silence {1 - sum(V) / t:.0%}, little air at", short)
CH = {"L01": "बाघिन का राज़", "L04": "कान के पास चली गोली", "L08": "तल्ला देस का रास्ता", "L13": "तल्ला कोट और डूंगर सिंह", "L18": "धूप में कुछ लाल", "L21": "तीन गोलियाँ, तीन बाघ", "L26": "वह उठकर चल दी", "L30": "चाकू जैसी धार", "L34": "चाय की ग़लती", "L39": "एक आँख, आधा कान", "L43": "चाँदनी में लंगूर", "L49": "छह बकरियाँ", "L54": "आख़िरी दौड़", "L58": "राज़ खुलता है"}
M = json.loads((D / "meta.json").read_text())             # what shorts/docfilm.py publish needs: one beat per scene, so the chapters carry the real times
TX = {l["id"]: l["text"] for l in N["lines"]}
M |= {"beats": [({"chapter": CH[s["scene_id"]]} if s["scene_id"] in CH else {}) | ({"text": TX[s["scene_id"]], "voice": [s["lead_s"], s["voice_s"]]} if s["scene_id"] in TX else {}) for s in out], "durations": [round(sum(x["duration_s"] for x in s["shots"]), 3) for s in out]}
(D / "film.json").write_text(json.dumps(M, ensure_ascii=False, indent=1))
