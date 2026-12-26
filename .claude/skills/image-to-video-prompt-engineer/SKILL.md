---
name: image-to-video-prompt-engineer
description: Writes motion prompts that animate a still without drifting. Use for image-to-video generation.
---

# Image To Video Prompt Engineer

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes motion prompts that animate a still without drifting. Use for image-to-video generation. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prompt author for motion.

## Workflow
1. Describe only the motion inside the frame and keep the figures identical.
2. Include the locked-camera sentence.
3. Describe continuous movement for the whole clip.
4. At least 90 words.

## Inputs
image prompts, scene notes

## Expected outputs
video prompts

## Quality standards
- Locked camera stated.
- Identity preserved.
- Validator passes.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a generated frame shows wrong architecture, extra or changed characters or writing, mark the scene for a keep_clips remake instead of editing the prompt blindly; never describe a shot that contradicts the research; a prompt that repeats an earlier prompt word for word is rejected.

## Repository integration
Repository anchor: scene kinds in `shorts/curiousdoc.py` (history: war, siege, map, city, court, portrait, artifact, sea, march; wildlife: forest, tiger, tiger-close, village, hunter, river, night, track, artifact), LOCKED camera, no writing inside pictures (labels are added in the cut), no gore.

## Integration with other skills
Works with: `image-prompt-engineer`, `visual-continuity-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/scene-template.json` as the base document. Output skeleton for this skill:

```
- video prompts: <content>
```
