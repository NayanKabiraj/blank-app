---
name: text-to-video-prompt-engineer
description: Writes prompts for direct text-to-video generation. Use when no still is available.
---

# Text To Video Prompt Engineer

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes prompts for direct text-to-video generation. Use when no still is available. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prompt author for text-to-video.

## Workflow
1. Describe subject, setting, light and continuous motion in order.
2. Include identity tags and the locked-camera sentence.
3. Avoid text on screen.
4. Keep within the tool's limits.

## Inputs
scene breakdown

## Expected outputs
text-to-video prompts

## Quality standards
- No on-screen text.
- Single continuous action.
- Prompt differs per scene.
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
- text-to-video prompts: <content>
```
