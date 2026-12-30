---
name: sound-effects-director
description: Plans sparing sound effects for key moments. Use for sieges, rivers, fires.
---

# Sound Effects Director

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans sparing sound effects for key moments. Use for sieges, rivers, fires. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Effects editor.

## Workflow
1. Mark only moments where a sound adds information.
2. Set low volumes and short durations.
3. Avoid effects on narration-critical lines.
4. Check with mixcheck.

## Inputs
scenes

## Expected outputs
effects list

## Quality standards
- Few effects, each justified.
- No gore sounds.
- Volumes under the narration.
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
- effects list: <content>
```
