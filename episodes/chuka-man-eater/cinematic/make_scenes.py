"""Shot list of the cinematic animated sample; every clip is played once, forwards. Voice lengths come from durations.json."""
import json
from pathlib import Path
D = Path(__file__).parent; V = json.loads((D / "durations.json").read_text())
sh = lambda n, i, d: {"clip": f"ChukaK_k{n:02d}", "in": i, "duration_s": d}
W, G, Y = (250, 240, 214), (170, 176, 160), (240, 176, 60)
card = lambda d, *r: {"duration_s": d, "card": r}
S = [  # id, lead, voice line, music_off_from, shots
 ("K0", 0, None, None, [sh(0, 0, 6.0)]),
 ("K1", .6, 0, None, [sh(1, 0, 7.6), sh(2, 0, 5.8)]),
 ("K2", .5, 1, None, [sh(3, 0, 6.4), sh(4, 0, 6.2)]),
 ("K3", .4, 2, 10.4, [sh(5, 0, 5.6), sh(6, 0, 4.8), sh(7, 0, 4.4)]),
 ("T", 0, None, None, [card(4.0, (480, "चूका का आदमख़ोर", 170, W), (640, "SHADOWS OF THE JUNGLE", 54, Y))]),
 ("K4", 1.4, 3, None, [sh(8, 0, 8.0), sh(9, 0, 8.0)]),
 ("K5", .5, 4, None, [sh(10, 0, 7.6), sh(11, 0, 7.4)]),
 ("K6", .4, 5, None, [sh(12, 0, 5.2), sh(13, 0, 5.2)]),
 ("K7", .3, 6, None, [sh(14, 0, 7.8), sh(15, 0, 6.4)]),
 ("K8", .1, 7, None, [sh(13, 5.2, 2.4), sh(16, 0, 3.4), sh(17, 0, 4.4), sh(18, 0, 6.8)]),
 ("K9", .8, 8, None, [sh(19, 0, 7.9), sh(20, 0, 7.1)]),
 ("K10", .1, 9, None, [sh(21, 0, 3.4), sh(22, 0, 5.8), sh(23, 0, 5.2)]),
 ("K11", .5, 10, 14.0, [sh(24, 0, 8.0), sh(25, 0, 8.0)]),
 ("E", 0, None, None, [card(6.5, (420, "थाक में उस दिन क्या हुआ?", 140, W), (600, "CINEMATIC SAMPLE", 50, Y), (820, "जिम कॉर्बेट की किताब पर आधारित, हमारे अपने शब्दों में", 44, G), (890, "चित्र और आवाज़ एआई से बने हैं। कुछ दृश्य नाटकीय हैं।", 44, G))]),
]
out, seen = [], {}
for i, lead, v, off, shots in S:
    sc = {"scene_id": i, "act": "card" if "card" in shots[0] else "paint", "lead_s": lead, "voice_s": None if v is None else V[v], "music_off_from": off, "shots": shots}
    if v is not None: sc["voice_from"] = round(sum(V[:v]), 2); assert lead + V[v] <= sum(x["duration_s"] for x in shots), i
    out.append(sc)
    for x in shots:
        if x.get("clip"):
            assert x["in"] >= seen.get(x["clip"], 0) and x["in"] + x["duration_s"] <= 8.0, x
            seen[x["clip"]] = x["in"] + x["duration_s"]
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": out}, ensure_ascii=False, indent=1))
t = sum(x["duration_s"] for s in out for x in s["shots"]); print(round(t, 1), f"s, no replay, silence {1 - sum(V) / t:.0%}")
