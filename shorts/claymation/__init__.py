"""Claymation format (owner decision 6 Dec 2026, CLAUDE.md rule 39): real clay stop-motion made with headless Blender (the `bpy` module, CPU) and the vendored skill `.claude/skills/blender-claymation` (claylib, MIT).

Claude AUTHORS a Blender scene per video, `shorts/claymation/scenes/<id>/scene.py` (reference: `goldfish_memory`), driven by the narration timeline; the plan's `animation_pack` is that folder name.
Reusable clay props live in `props.py` (index `LIBRARY.md`) and grow with every video.

    build.py   narration -> timeline -> scene.py frames (12 fps on twos) -> grain, vignette, ASS captions -> voice and music mix
    run.py     entry point, same CLI as shorts.paperui.run (same plan schema, thumbnail, upload queue and history)
"""
from pathlib import Path

SCENES = Path(__file__).resolve().parent / "scenes"


def pack_exists(pack: str) -> bool:
    return bool(pack) and (SCENES / pack / "scene.py").exists()
