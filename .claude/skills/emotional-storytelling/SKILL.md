---
name: emotional-storytelling
description: Adds human stakes through documented moments, roles and consequences. Use to make large events personal.
---

# Emotional Storytelling

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Adds human stakes through documented moments, roles and consequences. Use to make large events personal. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Finds the people inside the history.

## Workflow
1. Pick one or two documented human moments per chapter (a soldier, a merchant, an animal, a village).
2. Write them with concrete detail from sources.
3. Avoid melodrama and invented feelings; use what the sources report.
4. Connect each moment to the larger cause.

## Inputs
dossier, character sheets

## Expected outputs
human-moment lines

## Quality standards
- No invented thoughts or speech.
- Emotion comes from facts and pacing.
- Sensitive events handled without gore.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `story-hook-creator`, `chapter-architect`, `pacing-optimizer`, `story-continuity-editor`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- human-moment lines: <content>
```
