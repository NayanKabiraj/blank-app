# Cinematic 3D engine (shorts/cinematic3d)

Blender (Python API, headless) + FFmpeg. An **additive, opt-in** way to turn an existing narration into a camera-travelling 3D explainer. It never uploads and does not touch the Paper UI pipeline, the daily run or any workflow that publishes. Skills: `.claude/skills/{cinematic-director,blender-animation,2d-motion-graphics,cinematic-lighting,camera-choreography,visual-effects,scene-storytelling}`.

## Install (no GPU, no display)
```bash
pip install -r shorts/requirements-cinematic3d.txt          # or: bash .claude/skills/blender-animation/scripts/install_bpy.sh /tmp/bpyenv
export CINEMATIC3D_PYTHON=/tmp/bpyenv/bin/python            # only if bpy lives in another venv
sudo apt-get install -y libegl1 libgl1-mesa-dri libglx-mesa0   # only if you want Eevee; Cycles CPU needs nothing
```
FFmpeg (with `xfade`) is required. The channel's own Python (TTS venv) does not need bpy: `render.py` runs Blender in a subprocess.

## Use
```bash
python -m shorts.cinematic3d.run --plan-file plan.json --lang en --preview --out /tmp/c3d   # contact sheet + preview.mp4
python -m shorts.cinematic3d.run --plan-file plan.json --lang en --out /tmp/c3d --remember   # final, adds the look to data/cinematic3d/history.json
python -m shorts.cinematic3d.sample --narration voice.wav --out /tmp/sample [--preview]      # the 10 s reference scene (seasons)
python3 .claude/skills/cinematic-director/scripts/plan_video.py "Why do we have seasons?" "Space & Universe"   # look only, no Blender
```
Plans are the normal `shorts.plan` plans: the narration scenes and timings come from the existing voice track (`compose._voice_track`), so animation is synchronised to narration that already exists.

## What it does
- **Style by topic** (`styles.py`): space (volumetric starfields, camera travel), science (3D demonstrations), history (warm atmosphere), technology (neon motion graphics), myth busting (split stage, transformations), nature. Palette, camera grammar, layout, transitions and effects are seeded per topic; the **ledger** (`data/cinematic3d/history.json`) guarantees that no two videos share the same signature.
- **Director** (`director.py`): scenes, callouts timed to the spoken word (`audio.find_phrase_time`), avatar poses, mouth movement from the narration envelope.
- **Blender layer** (`blender/`): procedural materials, camera rigs (orbit-dolly, crane-down, push-in with rack focus, parallax slide, handheld, whip pan), lighting presets, starfields, dust, sparkles, drawing curves, pop-in text, transformations, cartoon avatar (primitives, no add-ons).
- **FFmpeg** (`transitions.py`, `render.py`): xfade chains, glow, Lanczos 2x upscale, loudnorm, mux.
- **Quality control** (`quality.py`): dimensions, duration, fps, black frames, frozen frames, frame-to-frame smoothness (jump ratio), narration sync, repetition against the ledger, render errors. A failed check exits non-zero.

## Hardware (measured, 4 vCPU, no GPU)
| step | cost |
|---|---|
| preview (270x480, 8 samples, every 6th frame) | about 1 s per rendered frame, a 10 s scene in under a minute |
| final (540x960, 16 samples, denoised, motion blur) | about 5 s per frame: a 10 s scene at 24 fps is about 20 min; a 45-60 s Short about 1.5-2 h |
| memory | under 2 GB; procedural materials only, no textures |
Rendering at 540x960 and upscaling to 1080x1920 keeps a 45-60 s Short feasible on a CPU runner; a GPU runner or Eevee on real GL cuts that by 5-10x (`CINEMATIC3D_ENGINE=EEVEE`).

## Settings and honest limits
- The brief asked for 5 English videos a day with manual publishing. The repository's current production settings are 6 uploads a day, English + Hindi, public with spaced release (CLAUDE.md rules 6, 11, 16, 33). This engine does not change them: it produces files only. Wiring it into a daily schedule is an owner decision (CPU time alone makes a full daily batch of 45-60 s finals impractical on a hosted runner).
- Hindi on-screen text needs a Devanagari font path in the spec (`font`); the callouts fall back to Latin glyphs without it.
- The avatar is a simple primitive cartoon; character animation is poses plus lip flap, not a rigged performance.
- Only the `seasons` demo set is bespoke; other topics use the family's generic set (planet / molecule / etc.) and need a new function in `blender/scenes.py` for a tailored demonstration.
- Workflow: `.github/workflows/cinematic3d.yml` (manual dispatch) renders a preview or the sample and uploads it as an artifact only.
