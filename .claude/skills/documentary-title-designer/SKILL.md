---
name: documentary-title-designer
description: Designs the title card and lower-third labels. Use for branding the film's look.
---

# Documentary Title Designer

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Designs the title card and lower-third labels. Use for branding the film's look. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Title and label design.

## Workflow
1. Write the title card text and label style.
2. Keep labels short (place, date).
3. Avoid text inside generated pictures; labels are added in the cut.
4. Match the channel branding.

## Inputs
title, labels

## Expected outputs
title and label spec

## Quality standards
- Readable at phone size.
- Consistent fonts.
- No text baked into pictures.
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
- title and label spec: <content>
```
