"""Claymation format (owner decision, 6 Dec 2026: "push the claymation style for all videos and shorts", CLAUDE.md rule 39).

The SAME plan schema as every style (`shorts.plan.Plan`; each scene's `graphic` is built as a clay diorama, `animation_pack` = "claymation") with the same voice, closing line, thumbnail, upload queue and history.
Blender (the `bpy` module, CPU) renders a stop-motion set "on twos" at 12 fps with the vendored skill `.claude/skills/blender-claymation` (claylib, MIT); FFmpeg adds grain, captions and the voice/music mix.

    scene.py   runs inside a Python that has bpy: reads the cfg JSON (env CLAY_CFG) and renders frames
    build.py   narration -> timing -> cfg -> frames -> clip -> captions -> mix (build_short)
    run.py     entry point, same CLI as shorts.paperui.run
"""
