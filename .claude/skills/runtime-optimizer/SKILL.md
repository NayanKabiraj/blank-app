---
name: runtime-optimizer
description: Tunes the final runtime by trimming or extending lines and scenes. Use when the cut misses its target.
---

# Runtime Optimizer

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Tunes the final runtime by trimming or extending lines and scenes. Use when the cut misses its target. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Runtime control.

## Workflow
1. Compare the cut with the tier target.
2. Trim repetitive lines or add a missing context beat.
3. Re-estimate runtime.
4. Re-run checks after edits.

## Inputs
script, durations

## Expected outputs
revised script

## Quality standards
- Within 5 percent of target.
- Cuts do not remove claims that later lines rely on.
- Facts unchanged.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Never claim a clip, voice track or export exists unless the tool or workflow log confirms it; if the freeze gate fails, remake the offending clip (lively motion) rather than lowering the gate; keep all clips with a keep-all run before the final cut.

## Repository integration
Repository anchor: `shorts/docfilm.py` (cut, no zoom or pan, crossfades, labels, end screen, chapters, freeze gate), `shorts/curiousdoc.py film`, workflow `docfilm.yml`, and the VideoExpress runner `videoexpress.yml`.

## Integration with other skills
Works with: `documentary-quality-controller`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- revised script: <content>
```
