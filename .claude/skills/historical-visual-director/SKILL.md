---
name: historical-visual-director
description: Sets accurate architecture, costume, weapons and geography for history scenes. Use for every history film.
---

# Historical Visual Director

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Sets accurate architecture, costume, weapons and geography for history scenes. Use for every history film. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Keeps pictures historically plausible without inventing certainty.

## Workflow
1. Write a period and place sheet from the dossier (architecture, dress, arms, ships).
2. Insert it into prompts so the generator avoids wrong styles (no East Asian roofs in a European scene).
3. Mark reconstructions.
4. Keep the style bible consistent across scenes.

## Inputs
dossier, character sheets

## Expected outputs
period sheet and per-scene additions

## Quality standards
- No anachronistic objects.
- Costumes consistent per faction.
- Reconstructed visuals are labelled as such.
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
- period sheet and per-scene additions: <content>
```
