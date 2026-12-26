---
name: audio-mixer
description: Sets final levels and checks the balance. Use at the final mix.
---

# Audio Mixer

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Sets final levels and checks the balance. Use at the final mix. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Mix engineer.

## Workflow
1. Set clip sound, ambience and music volumes from config.
2. Run `python3 -m shorts.mixcheck` on the composition.
3. Measure loudness of the final cut and compare with the target.
4. Fix imbalance by lowering beds.

## Inputs
composition files

## Expected outputs
mix report

## Quality standards
- mixcheck passes.
- Loudness consistent across the film.
- Narration clarity first.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Narration must stay on top: if music or ambience masks it, lower the bed, never the voice; a sound that does not match its picture is removed; report any mix that fails mixcheck.

## Repository integration
Repository anchor: music `quiet-dawn` (history) or `hollow-corridor` (wildlife) at volume 0.06, clip sound at most 0.1, ambience ids (night-crickets, forest-morning, wind-open, fire-crackle) at 0.08, checked with `python3 -m shorts.mixcheck`.

## Integration with other skills
Works with: `audio-quality-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- mix report: <content>
```
