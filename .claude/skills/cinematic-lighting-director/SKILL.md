---
name: cinematic-lighting-director
description: Specifies lighting and atmosphere per scene. Use for mood control.
---

# Cinematic Lighting Director

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Specifies lighting and atmosphere per scene. Use for mood control. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Lighting design.

## Workflow
1. Map light to emotion (golden hour for hope, grey dawn for loss, torchlight for tension).
2. Specify direction, quality and colour.
3. Keep continuity inside a scene sequence.
4. Avoid over-dark frames that hide the subject.

## Inputs
emotion map, scenes

## Expected outputs
lighting notes per scene

## Quality standards
- Light supports the story beat.
- Subject always readable.
- Consistent inside a sequence.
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
- lighting notes per scene: <content>
```
