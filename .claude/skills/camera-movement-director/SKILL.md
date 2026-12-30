---
name: camera-movement-director
description: Defines camera behaviour; in this studio the camera is locked and movement is inside the frame. Use to write motion lines.
---

# Camera Movement Director

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Defines camera behaviour; in this studio the camera is locked and movement is inside the frame. Use to write motion lines. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Motion director under a locked-camera policy.

## Workflow
1. Write what moves inside the frame (smoke, flags, ripples, people).
2. State 'no zoom, no pan, no tilt' in every video prompt.
3. Keep movement continuous across the clip length.
4. Avoid sudden changes that cause freezes in the cut.

## Inputs
scenes

## Expected outputs
motion lines

## Quality standards
- Camera never moves.
- Motion lasts the full clip.
- End-screen clip is lively (flames, birds, smoke).
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a generated frame shows wrong architecture, extra or changed characters or writing, mark the scene for a keep_clips remake instead of editing the prompt blindly; never describe a shot that contradicts the research; a prompt that repeats an earlier prompt word for word is rejected.

## Repository integration
Repository anchor: scene kinds in `shorts/curiousdoc.py` (history: war, siege, map, city, court, portrait, artifact, sea, march; wildlife: forest, tiger, tiger-close, village, hunter, river, night, track, artifact), LOCKED camera, no writing inside pictures (labels are added in the cut), no gore.

## Integration with other skills
Works with: `image-prompt-engineer`, `image-to-video-prompt-engineer`, `visual-continuity-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/scene-template.json` as the base document. Output skeleton for this skill:

```
- motion lines: <content>
```
