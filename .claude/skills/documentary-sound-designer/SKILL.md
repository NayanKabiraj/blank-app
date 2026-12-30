---
name: documentary-sound-designer
description: Plans the film's whole soundscape: voice, music, ambience, effects. Use after the script is locked.
---

# Documentary Sound Designer

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans the film's whole soundscape: voice, music, ambience, effects. Use after the script is locked. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Sound lead.

## Workflow
1. Read the emotion map and scene list.
2. Choose one music bed for the film and ambience per place.
3. Decide silences before reveals.
4. Write the audio plan with volumes.

## Inputs
scene breakdown, emotion map

## Expected outputs
audio plan

## Quality standards
- Narration is always the loudest element.
- Music is a bed (about 0.06), not a feature.
- Every sound has a reason in the picture.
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
- audio plan: <content>
```
