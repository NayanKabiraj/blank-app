---
name: cinematic-director
description: Direct a cinematic 3D explainer video end to end in this repository's Blender engine (shorts/cinematic3d). Use when the user asks for a cinematic, 3D, Blender, camera-travel or "film-like" explainer, when choosing a visual identity for a topic (space, science, history, technology, myth busting, nature), when planning shots, transitions and quality checks, or when a video must not look like any earlier one. It picks the look, the shot list and the checks; the other skills (blender-animation, camera-choreography, cinematic-lighting, visual-effects, 2d-motion-graphics, scene-storytelling) supply the craft.
---

# Cinematic director

You direct; the engine renders. The engine is `shorts/cinematic3d/` (Blender `bpy`, CPU first, FFmpeg composition). Narration already exists (the channel's strict TTS): **the picture follows the voice**, never the other way round.

## Workflow
1. **Read the plan and the narration timeline** (`compose._voice_track`): every scene's start, end and text are fixed.
2. **Pick the family** from the topic: `python3 .claude/skills/cinematic-director/scripts/plan_video.py "<topic>" "<niche>" 5` prints the look (palette, lighting, a camera grammar and layout per scene, transitions) and its unique signature. Families and what each one means visually: `references/style_families.md`.
3. **Make it different**: the look is seeded by the topic and checked against the ledger `data/cinematic3d/history.json`; a signature already used is rejected and the seed advances. Never copy a composition, camera order or transition sequence from another video. Record with `--remember` only after the checks pass.
4. **Write the shot list** with the scene-storytelling skill: callouts and avatar poses on the exact words (`audio.find_phrase_time`).
5. **Preview first** (`python -m shorts.cinematic3d.run --preview`: 270x480, 8 samples, every 6th frame, seconds per scene). Fix framing, continuity and timing before any final render.
6. **Final render**, then the checks (below). A video with a failed check is not finished.

## Direction rules (see references/direction.md)
- One idea per scene, one camera idea per scene (a push-in, an orbit, a crane, a slide), never two moves fighting.
- Cameras never repeat on neighbouring scenes; layouts alternate so the subject moves around the frame.
- Cut on narration beats; overlap transitions by 0.4 s; hide hard cuts in a whip pan or a fade, not a flash.
- Depth in every shot: foreground dust, a mid-ground subject, a background with parallax.
- The avatar is the presenter: lower corner, mouth follows the voice, pose changes on the beats (point, present, think).
- Text is short (at most 4 words), placed near the subject, never over the avatar.

## Quality checklist (automated in `quality.run_checks`)
dimensions, duration, black frames, frozen frames, frame-to-frame smoothness, narration sync, repetition against the ledger, render errors. Add your own eyes: open the contact sheet once, check continuity (the same subject keeps its place and colour across cuts), then the final.

## Hardware
No GPU is assumed. Cycles on CPU with 16 samples and the denoiser; Eevee only with a real GPU. See the blender-animation skill.
