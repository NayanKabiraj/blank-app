---
name: documentary-quality-controller
description: Runs the quality gates (research, script, visuals, audio, final video) and writes the quality report. Use before every approval checkpoint.
---

# Documentary Quality Controller

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Runs the quality gates (research, script, visuals, audio, final video) and writes the quality report. Use before every approval checkpoint. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Gatekeeper.

## Workflow
1. Run all automated checks (curiousdoc check, videoexpress validate, mixcheck, docfilm check).
2. Review manual checks (hook, pronunciation, frames).
3. Write the quality report with pass, fail and notes.
4. Block the next stage on any mandatory failure.

## Inputs
project files

## Expected outputs
quality_report.md

## Quality standards
- Every gate is reported honestly.
- Failures block progress.
- Report is stored with the project.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Never claim a clip, voice track or export exists unless the tool or workflow log confirms it; if the freeze gate fails, remake the offending clip (lively motion) rather than lowering the gate; keep all clips with a keep-all run before the final cut.

## Repository integration
Repository anchor: `shorts/docfilm.py` (cut, no zoom or pan, crossfades, labels, end screen, chapters, freeze gate), `shorts/curiousdoc.py film`, workflow `docfilm.yml`, and the VideoExpress runner `videoexpress.yml`.

## Integration with other skills
Works with: `runtime-optimizer`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- quality_report.md: <content>
```
