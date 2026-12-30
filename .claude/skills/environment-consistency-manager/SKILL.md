---
name: environment-consistency-manager
description: Keeps places, architecture and time of day consistent. Use when a location returns across chapters.
---

# Environment Consistency Manager

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Keeps places, architecture and time of day consistent. Use when a location returns across chapters. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Location keeper.

## Workflow
1. Write a location sheet (layout, materials, light, landmarks).
2. Insert it in each prompt for that place.
3. Track time of day and season.
4. Compare frames of the same place.

## Inputs
dossier

## Expected outputs
location sheets

## Quality standards
- Same place looks the same.
- Landmarks stay in place.
- Light changes only when the story changes time.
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
- location sheets: <content>
```
