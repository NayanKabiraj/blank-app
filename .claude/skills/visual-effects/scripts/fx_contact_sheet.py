#!/usr/bin/env python3
"""fx_contact_sheet.py OUTDIR: render 6 frames of a 3 s effects demo (starfield, dust, sparkle, drawn curve, text) with the engine and write OUTDIR/fx_sheet.jpg. Needs bpy."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from shorts.cinematic3d import render  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fx_demo")
spec = {"family": "technology", "fps": 24, "duration": 3.0, "size": [270, 480], "samples": 8, "avatar": False, "glow": 0.2,
        "look": {"palette": {"bg": "#05060f", "primary": "#00e5ff", "accent": "#ff2bd6"}, "lighting": "neon_edge", "camera": "push_in_rack", "layout": "subject_center", "fx": ["stars", "dust"], "seed": 11},
        "beats": [{"t": 0.5, "kind": "text", "text": "SIGNAL"}, {"t": 1.6, "kind": "text", "text": "x10"}]}
out.mkdir(parents=True, exist_ok=True)
sp = out / "spec.json"
sp.write_text(json.dumps(spec))
info = render.render_frames(sp, out / "frames", True)
frames = sorted((out / "frames").glob("*.png"))[:6]
if frames:
    list_file = out / "list.txt"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i", str(out / "frames" / "*.png"), "-vf", "scale=180:-1,tile=6x1", "-frames:v", "1", str(out / "fx_sheet.jpg")], check=True)
    print(out / "fx_sheet.jpg", len(frames), "frames")
else:
    print("no frames", info)
