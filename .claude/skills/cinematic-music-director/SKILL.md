---
name: cinematic-music-director
description: Chooses and places music: one calm bed for history (quiet-dawn), a dark ambient bed for wildlife (hollow-corridor). Use when scoring.
---

# Cinematic Music Director

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Chooses and places music: one calm bed for history (quiet-dawn), a dark ambient bed for wildlife (hollow-corridor). Use when scoring. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Music supervisor.

## Workflow
1. List catalog tracks with moods (Videosly find_options).
2. Choose a bed that stays under narration for the whole runtime.
3. Set the volume at 0.06 and confirm with a sample.
4. Record the choice in config.

## Inputs
emotion map, series

## Expected outputs
music choice and volume

## Quality standards
- Owner choices respected (quiet-dawn history, hollow-corridor wildlife).
- No track that overwhelms narration.
- Rights come from the platform catalog.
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
- music choice and volume: <content>
```
