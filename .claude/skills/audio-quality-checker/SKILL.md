---
name: audio-quality-checker
description: Final audio QA: clarity, noise, sync, levels. Use before export.
---

# Audio Quality Checker

Category: Audio and sound design. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Final audio QA: clarity, noise, sync, levels. Use before export. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Audio gate.

## Workflow
1. Check mean volume and peaks of the cut.
2. Check sync of lines and scenes.
3. Check for gaps, clicks and silence where there should be voice.
4. Return pass or fix list.

## Inputs
final cut

## Expected outputs
audio QA report

## Quality standards
- No clipping.
- Voice intelligible throughout.
- Sync verified.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Narration must stay on top: if music or ambience masks it, lower the bed, never the voice; a sound that does not match its picture is removed; report any mix that fails mixcheck.

## Repository integration
Repository anchor: music `quiet-dawn` (history) or `hollow-corridor` (wildlife) at volume 0.06, clip sound at most 0.1, ambience ids (night-crickets, forest-morning, wind-open, fire-crackle) at 0.08, checked with `python3 -m shorts.mixcheck`.

## Integration with other skills
Works with: `audio-mixer`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- audio QA report: <content>
```
