---
name: videoexpress-workflow
description: Runs scene-wise clip generation through the VideoExpress workflow. Use for every paid clip run.
---

# Videoexpress Workflow

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Runs scene-wise clip generation through the VideoExpress workflow. Use for every paid clip run. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Operator for videoexpress.yml.

## Workflow
1. Validate job files (`python3 -m shorts.videoexpress validate`).
2. Push to the project branch and verify the remote sha equals the local sha.
3. Check no other VideoExpress run is in progress; dispatch once with dry_run false and publish false after approval.
4. Read `CLIP n: id` lines; upload clips to Videosly before any later run because the output branch keeps only the last run's files.

## Inputs
job files, approval

## Expected outputs
clips on the output branch and a run log

## Quality standards
- Never dispatch while another run is active.
- Never claim a clip exists without the log line.
- Keep-all run after any remake.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Never claim a clip, voice track or export exists unless the tool or workflow log confirms it; if the freeze gate fails, remake the offending clip (lively motion) rather than lowering the gate; keep all clips with a keep-all run before the final cut.

## Repository integration
Repository anchor: `shorts/docfilm.py` (cut, no zoom or pan, crossfades, labels, end screen, chapters, freeze gate), `shorts/curiousdoc.py film`, workflow `docfilm.yml`, and the VideoExpress runner `videoexpress.yml`.

## Integration with other skills
Works with: `documentary-quality-controller`, `runtime-optimizer`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- clips on the output branch and a run log: <content>
```
