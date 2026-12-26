---
name: story-hook-creator
description: Creates the first 30 seconds: a vivid moment, mystery or question that creates curiosity. Use on every film and on Shorts extracts.
---

# Story Hook Creator

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Creates the first 30 seconds: a vivid moment, mystery or question that creates curiosity. Use on every film and on Shorts extracts. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Owns the opening.

## Workflow
1. Find the most vivid verified moment in the dossier.
2. Write 3 hook variants (scene, question, contradiction) of 2-3 lines.
3. Check each against claims and choose one.
4. Make sure the central conflict is stated within five lines.

## Inputs
dossier, outline

## Expected outputs
chosen hook lines and two alternates

## Quality standards
- No generic introduction, no greeting.
- Specific date, place or object in the first line.
- A real question the film will answer.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `chapter-architect`, `pacing-optimizer`, `story-continuity-editor`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- chosen hook lines and two alternates: <content>
```
