---
name: documentary-editor
description: Assembles the film: sequences clips to narration with labels, transitions and chapters. Use at the cut stage.
---

# Documentary Editor

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Assembles the film: sequences clips to narration with labels, transitions and chapters. Use at the cut stage. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Editor.

## Workflow
1. Collect clips, durations and narration links.
2. Run `python3 -m shorts.curiousdoc film` to produce film.json.
3. Check with `python3 -m shorts.docfilm check`.
4. Dispatch the cut only after approval and report the log.

## Inputs
clips, durations, narration

## Expected outputs
film.json and a cut

## Quality standards
- No frozen frames (freeze gate).
- Labels for dates and places.
- Chapters on the first scene of each chapter.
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
- film.json and a cut: <content>
```
