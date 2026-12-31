"""One-minute 2D sample with sound effects: the attack (L06-L08) and the shot in the ravine (L30). `sfx`: clip -> [[sound, second of the shot, peak dB, cut after s]]."""
import json, sys
from pathlib import Path
D = Path(__file__).parent; V = json.loads((D.parent / "film/durations.json").read_text())
at = lambda n: round(sum(V[:n - 1]), 3)
sh = lambda c, i, d, **k: {"clip": f"Chuka2_{c}", "in": i, "duration_s": d, **k}
sc = lambda n, lead, *s: {"scene_id": f"L{n:02d}", "act": "paint", "lead_s": lead, "voice_from": at(n), "voice_s": V[n - 1], "music_off_from": None, "shots": list(s)}
card = lambda i, d, *r: {"scene_id": i, "act": "card", "lead_s": 0, "voice_s": None, "music_off_from": None, "shots": [{"duration_s": d, "card": r}]}
W, Y = (250, 240, 214), (240, 176, 60)
S = [sc(6, .9, sh("011b", 0, 3.7), sh("012", 0, 5.3)),
     sc(7, .4, sh("013b", 0, 4.4), sh("014c", 0, 4.7), sh("015c", 0, 4.6)),
     sc(8, .2, sh("016b", .6, 4.5), sh("017c", 1.6, 3.1), sh("018b", 3.5, 3.5), sh("019b", 0, 5.9)),
     sc(30, .5, sh("078", 0, 4.9, zoom=1.12, zx=1, zy=.3), sh("079", 0, 5.1, zoom=1.25, zx=1, zy=.2), sh("080b", 1.92, 4.3), sh("081", .9, 4.6)),
     card("E", 3.5, (470, "चूका का आदमख़ोर", 160, W), (640, "2D + SOUND EFFECTS SAMPLE", 50, Y))]
X = {"012": [["steps", .2, -17, 3.6], ["growl2", 2.6, -9]], "013b": [["heart", .1, -9, 3.6]], "014c": [["beast", .2, -12, 4.4], ["heart", 1.0, -11, 3.4]],
     "015c": [["hooves", 0, -10, 4.3]], "016b": [["run", .4, -12], ["run", 2.3, -9], ["growl2", 1.6, -12, 2.6], ["riser", 1.0, -13, 3.4]],
     "017c": [["run", 0, -12, .9], ["whoosh2", .75, -7], ["roar", .85, -20, 1.7], ["boom", 1.6, -4], ["snap2", 1.65, -6]], "018b": [["snap2", .5, -8], ["thud", 0, -8], ["growl", .7, -13], ["snap", 1.0, -7], ["boom", 2.15, -7], ["snap2", 2.2, -7]], "019b": [["heart", .3, -13, 3.6]],
     "078": [["steps", .4, -19, 3.5]], "079": [["growl2", 1.4, -12], ["heart", 2.2, -11, 3.0]], "080b": [["heart", 0, -9, 3.5], ["rifle", 3.75, -2.5], ["boom", 3.76, -6]], "081": [["roar", .4, -13, 2.6], ["run", 1.2, -11]]}
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "sfx_dir": sys.argv[1], "sfx": {f"Chuka2_{k}": v for k, v in X.items()}, "scenes": S}, ensure_ascii=False, indent=1))
print(round(sum(x["duration_s"] for s in S for x in s["shots"]), 1), "s")
