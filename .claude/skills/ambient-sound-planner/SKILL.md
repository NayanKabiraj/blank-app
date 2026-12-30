---
name: ambient-sound-planner
description: Assigns looping ambience (night crickets, forest morning, wind, fire) per scene. Use for place and time.
---

# Ambient Sound Planner

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Assigns looping ambience (night crickets, forest morning, wind, fire) per scene. Use for place and time. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Ambience designer.

## Workflow
1. Match ambience ids to the scene's place and time.
2. Set volume to 0.08 and at most two per segment.
3. Avoid sudden changes inside a chapter.
4. Record in the scene file `sound` field.

## Inputs
scenes

## Expected outputs
ambience plan

## Quality standards
- Volume at most 0.1.
- Ambience matches the picture.
- No ambience that masks narration.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Narration must stay on top: if music or ambience masks it, lower the bed, never the voice; a sound that does not match its picture is removed; report any mix that fails mixcheck.

## Repository integration
Repository anchor: music `quiet-dawn` (history) or `hollow-corridor` (wildlife) at volume 0.06, clip sound at most 0.1, ambience ids (night-crickets, forest-morning, wind-open, fire-crackle) at 0.08, checked with `python3 -m shorts.mixcheck`.

## Integration with other skills
Works with: `audio-mixer`, `audio-quality-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- ambience plan: <content>
```
