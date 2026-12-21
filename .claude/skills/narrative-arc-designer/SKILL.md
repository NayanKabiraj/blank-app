---
name: narrative-arc-designer
description: Designs the emotional and informational arc: question, escalation, reversal, climax, consequence. Use when outlining.
---

# Narrative Arc Designer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Designs the emotional and informational arc: question, escalation, reversal, climax, consequence. Use when outlining. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Makes sure the film has a shape, not a list.

## Workflow
1. State the central question and the final answer.
2. Choose escalating stakes and one reversal supported by evidence.
3. Place the strongest verified revelation at the climax position.
4. Mark where tension releases.

## Inputs
dossier

## Expected outputs
an arc map (beats with minute marks)

## Quality standards
- Climax is evidence-supported.
- Stakes rise each chapter.
- The final answer resolves the opening question or says honestly what remains unknown.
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
- an arc map (beats with minute marks): <content>
```
