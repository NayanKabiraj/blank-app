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
python -m shorts.cinematic3d.sample --topic pythagoras --narration voice.wav --out /tmp/sample [--preview] [--fast]   # 10 s reference scenes: seasons, pythagoras
python3 .claude/skills/cinematic-director/scripts/plan_video.py "Why do we have seasons?" "Space & Universe"   # look only, no Blender
```
Plans are the normal `shorts.plan` plans: the narration scenes and timings come from the existing voice track (`compose._voice_track`), so animation is synchronised to narration that already exists.

## What it does
- **Style by topic** (`styles.py`): space (volumetric starfields, camera travel), science (3D demonstrations), history (warm atmosphere), technology (neon motion graphics), myth busting (split stage, transformations), nature. Palette, camera grammar, layout, transitions and effects are seeded per topic; the **ledger** (`data/cinematic3d/history.json`) guarantees that no two videos share the same signature.
- **Director** (`director.py`): scenes, callouts timed to the spoken word (`audio.find_phrase_time`), avatar poses, mouth movement from the narration envelope.
- **Blender layer** (`blender/`): procedural materials, camera rigs (orbit-dolly, crane-down, push-in with rack focus, parallax slide, handheld, whip pan), lighting presets, starfields, dust, sparkles, drawing curves, pop-in text, transformations, cartoon avatar (primitives, no add-ons).
- **FFmpeg** (`transitions.py`, `render.py`): xfade chains, glow, Lanczos 2x upscale, loudnorm, mux.
- **Quality control** (`quality.py`): dimensions, duration, fps, black frames, frozen frames, frame-to-frame smoothness (jump ratio), narration sync, repetition against the ledger, render errors. A failed check exits non-zero.

## Hardware (measured on 4 vCPU, no GPU, 540x960 render, 1 s of video = 24 frames)
| mode | cost per second of video | 10 s scene | notes |
|---|---|---|---|
| normal (16 samples, 24 fps) | 95 s | about 16 min | reference |
| `--fast` (render every 2nd frame, 8 samples, 3 bounces, transparent bounces 4, FFmpeg blends back to 24 fps) | 39 s | about 6.5 min (measured: 387 s) | 2.5x faster; one frame compared with the normal render: PSNR 42 dB, no visible difference |
| preview (270x480, 8 samples, every 6th frame) | 1 s per rendered frame | under a minute | for the contact sheet |
Memory stays under 2 GB (procedural materials only). A 45-60 s Short is about 30-40 min in `--fast` mode on this CPU; split the frame range across 4 runners for another 4x (not implemented yet). Eevee needs a GPU to be faster than Cycles here (`CINEMATIC3D_ENGINE=EEVEE`).

## Educational domains
`shorts/edu` (rule 38, skill `edu-studio`) maps each of the 30 domains to a family here (`styles.family_for_domain`; maths -> `math`, civics/economics/geography/language/culture -> `society`). Pass a domain id as the niche and the look follows.

## Settings and honest limits
- The brief asked for 5 English videos a day with manual publishing. The repository's current production settings are 6 uploads a day, English + Hindi, public with spaced release (CLAUDE.md rules 6, 11, 16, 33). This engine does not change them: it produces files only. Wiring it into a daily schedule is an owner decision (CPU time alone makes a full daily batch of 45-60 s finals impractical on a hosted runner).
- Hindi on-screen text needs a Devanagari font path in the spec (`font`); the callouts fall back to Latin glyphs without it.
- The avatar is a simple primitive cartoon; character animation is poses plus lip flap, not a rigged performance.
- Only the `seasons` and `pythagoras` demo sets are bespoke; other topics use the family's generic set (planet / molecule / etc.) and need a new function in `blender/scenes.py` for a tailored demonstration.
- Workflow: `.github/workflows/cinematic3d.yml` (manual dispatch) renders a preview or the sample and uploads it as an artifact only.
