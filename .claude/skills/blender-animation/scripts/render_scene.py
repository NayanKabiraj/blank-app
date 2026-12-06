#!/usr/bin/env python3
"""render_scene.py [spec.json] OUTDIR [--preview]: render a scene spec headlessly; without a spec, a tiny built-in space demo (2 s) is used. Prints the render info."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from shorts.cinematic3d import render  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) == 1:
    spec_path, out = None, Path(args[0])
else:
    spec_path, out = Path(args[0]), Path(args[1])
if spec_path is None:
    spec = {"family": "space", "fps": 24, "duration": 2.0, "size": [270, 480], "samples": 8, "avatar": True, "glow": 0.2,
            "look": {"palette": {"bg": "#02030a", "primary": "#5aa9ff", "accent": "#ffb347"}, "lighting": "sun_rim", "camera": "orbit_dolly", "layout": "subject_center", "fx": ["stars", "dust"], "seed": 3},
            "beats": [{"t": 0.6, "kind": "text", "text": "HELLO"}]}
    spec_path = Path(tempfile.mkdtemp()) / "spec.json"
    spec_path.write_text(json.dumps(spec))
print(json.dumps(render.render_frames(spec_path, out / "frames", "--preview" in sys.argv)))
