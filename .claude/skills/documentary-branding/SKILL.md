---
name: documentary-branding
description: Keeps channel identity consistent: series name, end screen, colours. Use for any film.
---

# Documentary Branding

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Keeps channel identity consistent: series name, end screen, colours. Use for any film. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Brand keeper.

## Workflow
1. Apply the series name and end-screen line.
2. Use the same fonts and colours.
3. Check the channel name (Echoes of Time).
4. Record brand rules in config.

## Inputs
channel brief

## Expected outputs
brand settings

## Quality standards
- Consistent across videos.
- Accurate channel name.
- No stolen branding.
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
- brand settings: <content>
```
