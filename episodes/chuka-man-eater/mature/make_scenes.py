"""Painted-to-noir test: colour drains into ink when the man-eater comes. Voice cuts are places in the approved cinematic recording."""
import json
from pathlib import Path
D = Path(__file__).parent
sh = lambda n, i, d: {"clip": f"ChukaP_{n}", "in": i, "duration_s": d}
sc = lambda i, lead, vf, v, off, *s: {"scene_id": i, "act": "paint", "lead_s": lead, "voice_from": vf, "voice_s": v, "music_off_from": off, "shots": list(s)}
S = [sc("A", .5, 10.6, 9.45, None, sh("p05", 0, 5.2), sh("p06", 0, 7.9)),
     sc("B", .5, 44.2, 6.9, None, sh("p01", 0, 7.9)),
     sc("C", .4, 77.7, 10.4, None, sh("p03", 0, 7.2), sh("p04", 1.9, 4.6)),
     sc("D", .1, 24.25, 6.15, None, sh("p02", 1.6, 6.4)),
     {"scene_id": "E", "act": "card", "lead_s": 0, "voice_s": None, "music_off_from": None, "shots": [{"duration_s": 3.5, "card": [(470, "चूका का आदमख़ोर", 160, (236, 226, 196)), (640, "PAINTED + NOIR TEST", 50, (232, 176, 60))]}]}]
(D / "05_scenes.json").write_text(json.dumps({"music": {"file": "assets/music/shadow-of-kumaon.mp3", "db": -22}, "scenes": S}, ensure_ascii=False, indent=1))
