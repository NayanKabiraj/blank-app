---
name: documentary-thumbnail-designer
description: Designs the film's thumbnail: one clear subject, three or four words. Use before publishing.
---

# Documentary Thumbnail Designer

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Designs the film's thumbnail: one clear subject, three or four words. Use before publishing. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Thumbnail design.

## Workflow
1. Pick a strong frame that shows the central subject.
2. Write a 2-line Hindi or English hook (`thumb` in script.json).
3. Run `python3 -m shorts.curiousdoc thumb`.
4. Look at the result at phone size.

## Inputs
frame, thumb text

## Expected outputs
thumbnail.jpg

## Quality standards
- High contrast, legible at small size.
- No misleading content.
- Matches the title promise.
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
- thumbnail.jpg: <content>
```
