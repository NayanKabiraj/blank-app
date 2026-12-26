---
name: character-consistency-manager
description: Keeps people and animals identical across scenes with fixed identity tags. Use for any film with a recurring figure.
---

# Character Consistency Manager

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Keeps people and animals identical across scenes with fixed identity tags. Use for any film with a recurring figure. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Identity keeper.

## Workflow
1. Create one identity tag per recurring figure (clothing, marks, colours).
2. Copy the tag word for word in every prompt where the figure appears.
3. Limit named figures per scene.
4. Compare frames of the same figure across scenes.

## Inputs
character sheets

## Expected outputs
identity tags and a consistency log

## Quality standards
- Tags repeated verbatim.
- At most two named figures per shot unless a wide shot.
- Drift is flagged for remake.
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
- identity tags and a consistency log: <content>
```
