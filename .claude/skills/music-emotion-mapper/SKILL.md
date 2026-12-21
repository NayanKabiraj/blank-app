---
name: music-emotion-mapper
description: Maps emotional beats to music intensity. Use when a single bed must still follow the story.
---

# Music Emotion Mapper

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Maps emotional beats to music intensity. Use when a single bed must still follow the story. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Emotion-to-music map.

## Workflow
1. List chapter emotions.
2. Choose relative intensity from the single bed by timing and ducking, not by changing volume above the cap.
3. Mark places for silence.
4. Cross-check with voice-emotion-director.

## Inputs
emotion map

## Expected outputs
intensity map

## Quality standards
- Never exceed the volume cap.
- Aligned with the voice emotion map.
- Documented.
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
- intensity map: <content>
```
