---
name: image-prompt-engineer
description: Writes complete image-generation prompts (120-220 words) with shot, subject, period, light and negatives. Use for every scene.
---

# Image Prompt Engineer

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes complete image-generation prompts (120-220 words) with shot, subject, period, light and negatives. Use for every scene. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prompt author for stills.

## Workflow
1. Combine style bible, shot, kind look, specific subject, period details and identity tags.
2. Add negatives: no text, no letters, no gore, no modern objects.
3. Keep within the generator's length limits and avoid quality-booster words.
4. Run `python3 -m shorts.videoexpress validate`.

## Inputs
scene breakdown, style bible

## Expected outputs
image prompts

## Quality standards
- 120-220 words, no repeats between scenes.
- Shot type appears early.
- Validator passes.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a generated frame shows wrong architecture, extra or changed characters or writing, mark the scene for a keep_clips remake instead of editing the prompt blindly; never describe a shot that contradicts the research; a prompt that repeats an earlier prompt word for word is rejected.

## Repository integration
Repository anchor: scene kinds in `shorts/curiousdoc.py` (history: war, siege, map, city, court, portrait, artifact, sea, march; wildlife: forest, tiger, tiger-close, village, hunter, river, night, track, artifact), LOCKED camera, no writing inside pictures (labels are added in the cut), no gore.

## Integration with other skills
Works with: `image-to-video-prompt-engineer`, `visual-continuity-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/scene-template.json` as the base document. Output skeleton for this skill:

```
- image prompts: <content>
```
