---
name: audio-transition-designer
description: Designs audio transitions between chapters: fades, silences, ambience crossfades. Use at assembly.
---

# Audio Transition Designer

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Designs audio transitions between chapters: fades, silences, ambience crossfades. Use at assembly. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Sound bridges.

## Workflow
1. Crossfade ambience across chapter boundaries.
2. Use a short silence before a reveal.
3. Avoid hard cuts of the music bed.
4. Record in the audio plan.

## Inputs
chapters

## Expected outputs
audio transitions

## Quality standards
- No clicks or abrupt cuts.
- Silences are intentional.
- Consistent across chapters.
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
- audio transitions: <content>
```
