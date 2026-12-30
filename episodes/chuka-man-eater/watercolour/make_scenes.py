"""Shot list of the watercolour sample; every clip is played once, forwards."""
import json
from pathlib import Path
D = Path(__file__).parent
sh = lambda n, i, d: {"clip": f"ChukaW_{n}", "in": i, "duration_s": d}
W, G, Y = (250, 243, 222), (170, 178, 160), (240, 176, 70)
card = lambda d, *r: {"duration_s": d, "card": r}
S = [  # id, lead, voice_from, voice_s, music_off_from, shots
 ("P0", 0, None, None, None, [sh("w01", 0, 4.4)]),
 ("P1", .4, 0, 4.9, None, [sh("w02", 0, 6.2)]),
 ("P2", .3, 4.9, 7.8, None, [sh("w03", 0, 5.4), sh("w01", 4.4, 3.4)]),
 ("P3", .3, 12.7, 9.8, 9.6, [sh("w04", 0, 3.9), sh("x05", 0, 4.4), sh("w06", 0, 5.1)]),
 ("T", 0, None, None, None, [card(3.2, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y))]),
 ("P5", .3, 28.1, 8.8, None, [sh("w07", 0, 7.8), sh("w08", 0, 1.8)]),
 ("P6", .2, 36.9, 8.5, None, [sh("w08", 1.8, 3.0), sh("w09", 0, 6.0)]),
 ("P7", .2, 45.4, 7.8, None, [sh("w09", 6.0, 1.9), sh("w10", 0, 2.2), sh("w11", 2.0, 4.4)]),
 ("P8", .3, 53.2, 8.7, None, [sh("w12", 0, 3.4), sh("x13b", 0, 3.0), sh("w14", 0, 4.0)]),
 ("E", 0, None, None, None, [card(4.5, (440, "फिर वह लौटा।", 150, W), (620, "WATERCOLOUR SAMPLE", 50, Y), (880, "चित्र और आवाज़ एआई से बने हैं", 44, G))]),
]
out = []
for i, lead, vf, v, off, shots in S:
    sc = {"scene_id": i, "act": "card" if "card" in shots[0] else "paint", "lead_s": lead, "voice_s": v, "music_off_from": off, "shots": shots}
    out.append({**sc, "voice_from": vf} if v else sc)
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": out}, ensure_ascii=False, indent=1))
seen = {}
for x in (x for s in out for x in s["shots"] if x.get("clip")):
    assert x["in"] >= seen.get(x["clip"], 0) and x["in"] + x["duration_s"] <= 8.0, x
    seen[x["clip"]] = x["in"] + x["duration_s"]
print(round(sum(x["duration_s"] for s in out for x in s["shots"]), 1), "s, no replay")
