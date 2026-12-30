---
name: cinematic-shot-planner
description: Chooses framing, angle and focal point per scene. Use with the scene director.
---

# Cinematic Shot Planner

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Chooses framing, angle and focal point per scene. Use with the scene director. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Cinematographer's shot list.

## Workflow
1. Pick shot size and angle that tell the story (wide for geography, low for scale, close for people).
2. Alternate shot types; avoid repetition.
3. Specify the focal point.
4. Note what moves inside the frame (the camera is locked).

## Inputs
scene breakdown

## Expected outputs
shot list

## Quality standards
- At least 4 shot types per job, none over a third.
- Camera is locked: no zoom, pan or tilt.
- Focal point is clear.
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
- shot list: <content>
```
