---
name: video-timeline-architect
description: Plans the master timeline: durations, chapter marks, end screen. Use before cutting.
---

# Video Timeline Architect

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans the master timeline: durations, chapter marks, end screen. Use before cutting. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Timeline planner.

## Workflow
1. Sum scene durations and compare with the runtime target.
2. Place chapter marks and the end screen.
3. Check each scene is 2-15 seconds.
4. Write the timeline file.

## Inputs
durations, chapters

## Expected outputs
timeline.json

## Quality standards
- Total within target.
- No scene out of range.
- Chapter marks valid.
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
- timeline.json: <content>
```
