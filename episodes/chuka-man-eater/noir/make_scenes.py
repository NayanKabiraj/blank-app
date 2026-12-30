"""Shot list of the dark noir comic sample; every clip is played once, forwards."""
import json
from pathlib import Path
D = Path(__file__).parent
sh = lambda n, i, d: {"clip": f"ChukaN_{n}", "in": i, "duration_s": d}
W, G, Y = (236, 226, 196), (150, 158, 160), (232, 176, 60)
card = lambda d, *r: {"duration_s": d, "card": r}
S = [  # id, lead, voice_from, voice_s, music_off_from, shots
 ("N0", 0, None, None, None, [sh("d01", 0, 4.0)]),
 ("N1", .6, 0, 4.9, None, [sh("d02", 0, 6.6)]),
 ("N2", .3, 4.9, 7.8, None, [sh("d03", 0, 5.2), sh("d01", 4.0, 3.7)]),
 ("N3", .3, 12.7, 9.8, 9.4, [sh("d04", 0, 6.2), sh("d05", 0, 3.6), sh("d06", 2.4, 3.6)]),
 ("T", 0, None, None, None, [card(3.2, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y))]),
 ("N5", .3, 28.1, 8.8, None, [sh("d07", 0, 7.9), sh("d08", 0, 1.8)]),
 ("N6", .2, 36.9, 8.5, None, [sh("d08", 1.8, 3.2), sh("d09", 0, 6.0)]),
 ("N7", .2, 45.4, 7.8, None, [sh("d10", 0, 5.2), sh("d11", 0, 4.6)]),
 ("E", 0, None, None, None, [card(4.5, (440, "फिर वह लौटा।", 150, W), (620, "NOIR COMIC SAMPLE", 50, Y), (880, "चित्र और आवाज़ एआई से बने हैं", 44, G))]),
]
out = []
for i, lead, vf, v, off, shots in S:
    sc = {"scene_id": i, "act": "card" if "card" in shots[0] else "noir", "lead_s": lead, "voice_s": v, "music_off_from": off, "shots": shots}
    out.append({**sc, "voice_from": vf} if v else sc)
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": out}, ensure_ascii=False, indent=1))
seen = {}
for x in (x for s in out for x in s["shots"] if x.get("clip")):
    assert x["in"] >= seen.get(x["clip"], 0) and x["in"] + x["duration_s"] <= 8.0, x
    seen[x["clip"]] = x["in"] + x["duration_s"]
print(round(sum(x["duration_s"] for s in out for x in s["shots"]), 1), "s, no replay")
