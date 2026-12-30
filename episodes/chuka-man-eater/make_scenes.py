"""Writes 05_scenes.json (the sample's shot list) from the measured narration lengths."""
import json
from pathlib import Path
D = Path(__file__).parent
prompts = {p["name"]: p["prompt"] for p in json.loads((D / "sample/clips_job.json").read_text())["prompts"]}
C = lambda n: f"ChukaS_c{n:02d}"
def sh(n, i, d, typ, zoom=1, zx=.5, zy=.5, **k):
    s = {"clip": C(n), "in": i, "duration_s": d, "type": typ, "zoom": zoom, "zx": zx, "zy": zy, "image_prompt": prompts[C(n)]}
    com = {x: k.pop(x) for x in ("freeze", "split") if x in k}
    return {**s, "comic": com, **k}
card = lambda d, *rows: {"duration_s": d, "type": "card", "card": rows}
W, G, Y = (244, 238, 222), (170, 170, 170), (240, 176, 50)
S = [
 ("S01a", "cold_open", ["HERO_01"], 1.0, 4.9, None, [sh(1, 0, 7.9, "low-angle")], ["open_question"]),
 ("S01b", "cold_open", ["HERO_01"], .3, 7.8, None, [sh(2, 0, 5, "extreme macro"), sh(2, 4, 3.9, "extreme macro", 1.5, .45, .35)], ["rising_stake"]),
 ("S01c", "cold_open", ["HERO_01"], .3, 9.8, 9.6, [sh(3, 0, 5.3, "pov"), sh(1, 3, 4.8, "medium", 1.8, .1, .6), sh(1, 7.8, 2.2, "panel freeze", 1.8, .1, .6, freeze=True)], ["central_question", "panel_freeze"]),
 ("TITLE", "card", [], 0, 0, None, [card(3.5, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y))], ["title"]),
 ("S02a", "act1", ["LAND_01"], .8, 5.6, None, [sh(4, 0, 7.4, "aerial")], ["change_of_scale"]),
 ("S02b", "act1", ["LAND_01"], .2, 8.8, None, [sh(5, 0, 5.2, "high-angle"), sh(5, 3.5, 4.4, "medium", 1.7)], []),
 ("S02c", "act1", ["HERO_01"], .2, 8.5, None, [sh(6, 0, 5, "wide tracking"), sh(6, 3.6, 4.3, "split panel", split=[C(9), 0.5])], ["split_panel"]),
 ("S02d", "act1", ["HERO_01"], .2, 7.8, None, [sh(7, 0, 5, "close-up"), sh(7, 3.8, 4, "extreme macro", 1.6, .35, .4)], []),
 ("S02e", "act1", ["HERO_01"], .3, 8.7, 8.9, [sh(8, 0, 4.7, "wide"), sh(8, 3.6, 4.2, "medium", 1.6), sh(8, 7.8, 2, "panel freeze", 1.6, freeze=True)], ["humour", "panel_freeze"]),
 ("S02f", "act1", ["HERO_01"], .3, 7.7, None, [sh(9, 2, 3.9, "extreme macro"), sh(2, 1, 5.3, "extreme macro", 1.9, .85, .85, callback=True, fact_card=["पहचान: टूटा हुआ दाँत", "निचला दायाँ दाँत  |  स्रोत: जिम कॉर्बेट, 1954"])], ["fact_card"]),
 ("S02g", "act1", ["LAND_01"], .4, 10.5, 10.2, [sh(10, 0, 7.8, "aerial"), sh(10, 3.2, 4.6, "medium", 1.7)], ["mini_cliffhanger"]),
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
