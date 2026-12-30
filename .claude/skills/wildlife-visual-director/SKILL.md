---
name: wildlife-visual-director
description: Directs photorealistic jungle and animal imagery for Corbett-style films. Use for the wildlife series.
---

# Wildlife Visual Director

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Directs photorealistic jungle and animal imagery for Corbett-style films. Use for the wildlife series. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Wildlife cinematography with accurate behaviour.

## Workflow
1. Fix the animal identity sentence and use it in every shot of that animal.
2. Choose natural settings (sal forest, river, village, night) that match the documented places.
3. Show hunters only from behind, never gore.
4. Use natural light and realistic anatomy.

## Inputs
wildlife dossier

## Expected outputs
wildlife style sheet and scene additions

## Quality standards
- One fixed animal identity per episode.
- No gore, no invented kills on screen.
- Habitat matches the region.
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
- wildlife style sheet and scene additions: <content>
```
