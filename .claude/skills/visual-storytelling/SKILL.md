---
name: visual-storytelling
description: Ensures the pictures carry meaning: symbols, contrast, progression. Use in review.
---

# Visual Storytelling

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Ensures the pictures carry meaning: symbols, contrast, progression. Use in review. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Visual editor of ideas.

## Workflow
1. Check that each picture supports the line and does not repeat its neighbour.
2. Add visual motifs that develop (a banner, a wall, a fire).
3. Use maps where geography changes.
4. Remove decorative scenes that carry no claim.

## Inputs
scenes

## Expected outputs
revised scene notes

## Quality standards
- Pictures serve claims.
- Motifs evolve with the story.
- No two adjacent scenes look the same.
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
- revised scene notes: <content>
```
