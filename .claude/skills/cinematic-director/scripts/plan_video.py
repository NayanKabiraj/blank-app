#!/usr/bin/env python3
"""Print the look and shot skeleton for a topic: plan_video.py "<topic>" "<niche>" <n_scenes> [--remember]. Runs anywhere (no Blender)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from shorts.cinematic3d import HISTORY, director, styles  # noqa: E402

topic, niche, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
timeline = [(i * 7.0, i * 7.0 + 7.0, f"scene {i + 1}") for i in range(n)]
plan = director.plan_video(topic, niche, timeline)
print(json.dumps({"family": plan["family"], "label": plan["look"]["label"], "palette": plan["look"]["palette"], "lighting": plan["look"]["lighting"], "cameras": plan["look"]["cameras"],
                  "layouts": plan["look"]["layouts"], "transitions": plan["transitions"], "signature": plan["look"]["signature"]}, indent=1))
if "--remember" in sys.argv:
    styles.remember(HISTORY, topic, plan["look"])
    print("remembered in", HISTORY)
