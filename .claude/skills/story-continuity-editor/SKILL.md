---
name: story-continuity-editor
description: Checks the script for repetition, contradictions and broken threads. Use after each draft.
---

# Story Continuity Editor

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Checks the script for repetition, contradictions and broken threads. Use after each draft. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Continuity editor for facts, names and promises.

## Workflow
1. List repeated facts and phrases and cut the weaker occurrence.
2. Check names, ages and spellings for consistency.
3. Check that every promise is paid off.
4. Report contradictions between chapters.

## Inputs
script.json

## Expected outputs
continuity report and edits

## Quality standards
- No fact appears twice without a new purpose.
- Names are consistent.
- Open loops are closed.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `story-hook-creator`, `chapter-architect`, `pacing-optimizer`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- continuity report and edits: <content>
```
