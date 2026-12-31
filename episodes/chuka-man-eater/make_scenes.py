"""Writes 05_scenes.json (the sample's shot list) from the measured narration lengths."""
import json
from pathlib import Path
D = Path(__file__).parent
prompts = {}
for f in ("clips_job", "clips_v2", "clips_v2_action", "clips_v2_remake", "clips_v2_remake2"):
    prompts.update({p["name"]: p["prompt"] for p in json.loads((D / f"sample/{f}.json").read_text())["prompts"]})
C = lambda n: f"ChukaS_{n}"
def sh(n, i, d, typ, zoom=1, zx=.5, zy=.5, **k):
    s = {"clip": C(n), "in": i, "duration_s": d, "type": typ, "zoom": zoom, "zx": zx, "zy": zy, "image_prompt": prompts[C(n)]}
    com = {x: k.pop(x) for x in ("freeze", "split", "border") if x in k}
    return {**s, "comic": com, **k}
card = lambda d, *rows: {"duration_s": d, "type": "card", "card": rows}
W, G, Y = (244, 238, 222), (170, 170, 170), (240, 176, 50)
S = [
 ("S01a", "cold_open", ["HERO_01"], 1.0, 4.9, None, [sh("c01", 0, 7.9, "low-angle")], ["open_question"]),
 ("S01b", "cold_open", ["HERO_01"], .3, 7.8, None, [sh("n01", 0, 4.6, "low-angle"), sh("c02", 0, 4.3, "extreme macro")], ["rising_stake"]),
 ("S01c", "cold_open", ["RIVAL_01", "HERO_01"], .3, 9.8, 9.6, [sh("a01", 0, 6.6, "comic panel", border=True), sh("n02", 0, 2.9, "close-up"), sh("n03", 0, 2.8, "close-up")], ["central_question", "comic_panel"]),
 ("TITLE", "card", [], 0, 0, None, [card(3.5, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y))], ["title"]),
 ("S02a", "act1", ["LAND_01"], .8, 5.6, None, [sh("c04", 0, 7.4, "aerial")], ["change_of_scale"]),
 ("S02b", "act1", ["LAND_01"], .2, 8.8, None, [sh("n04", 0, 4.2, "high-angle"), sh("n05", 0, 5.2, "wide tracking")], []),
 ("S02c", "act1", ["HERO_01"], .2, 8.5, None, [sh("n06", 0, 3.2, "low-angle"), sh("a02", 0, 3.4, "wide"), sh("c06", 1.2, 3.0, "wide tracking")], ["rising_stake"]),
 ("S02d", "act1", ["HERO_01"], .2, 7.8, None, [sh("n06", 3.3, 2.0, "low-angle"), sh("a03", 0, 3.4, "impact"), sh("n07", 1.0, 3.6, "medium")], ["attack"]),
 ("S02e", "act1", ["HERO_01"], .3, 8.7, None, [sh("n08", 0, 3.2, "wide tracking"), sh("a04", 0, 2.9, "impact"), sh("c08", 0, 4.3, "wide")], ["attack", "humour"]),
 ("S02f", "act1", ["HERO_01"], .3, 7.7, None, [sh("c09", 2, 3.4, "extreme macro"), sh("r09", 0, 5.8, "group", fact_card=["पहचान: टूटा हुआ दाँत", "निचला दायाँ दाँत  |  स्रोत: जिम कॉर्बेट, 1954"])], ["fact_card"]),
 ("S02g", "act1", ["LAND_01"], .4, 10.5, 10.2, [sh("c10", 0, 4.6, "aerial"), sh("s10", 0, 4.6, "medium"), sh("n10", 0, 3.2, "wide")], ["mini_cliffhanger"]),
 ("END", "card", [], 0, 0, None, [card(8, (400, "थाक से कौन नहीं लौटा?", 150, W), (560, "SAMPLE  |  ECHOES OF TIME", 50, Y),
   (820, "जिम कॉर्बेट की किताब पर आधारित, हमारे अपने शब्दों में", 44, G), (890, "चित्र और आवाज़ एआई से बने हैं। कुछ दृश्य नाटकीय हैं।", 44, G))], ["next_question"]),
]
t, scenes = 0, []
for i, act, ch, lead, v, off, shots, ret in S:
    d = round(sum(s["duration_s"] for s in shots), 2)
    scenes.append({"scene_id": i, "act": act, "start": round(t, 2), "duration_s": d, "characters": ch, "retention": ret, "lead_s": lead, "voice_s": v, "music_off_from": off, "shots": shots,
                   "accuracy": "dramatized" if i == "S01a" else "verified (single source)"}); t += d
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": scenes}, ensure_ascii=False, indent=1))
print(round(t, 1), 1 - sum(s[4] for s in S) / t)
