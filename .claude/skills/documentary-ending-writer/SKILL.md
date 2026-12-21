---
name: documentary-ending-writer
description: Writes the climax payoff, legacy and final thought, plus the closing line. Use for the last 90 seconds.
---

# Documentary Ending Writer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes the climax payoff, legacy and final thought, plus the closing line. Use for the last 90 seconds. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Owns the ending.

## Workflow
1. Resolve the central question or state what remains unknown.
2. List consequences and legacy with claim ids.
3. Write one memorable final thought, a comment question and the channel's like, share and subscribe closing line.
4. Check that nothing new is introduced after the climax.

## Inputs
arc map, dossier

## Expected outputs
ending lines

## Quality standards
- The ending answers the opening.
- Final thought is earned by evidence.
- Closing line is the last narration line.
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
- ending lines: <content>
```
