---
name: multi-perspective-storytelling
description: Presents the same event from several documented viewpoints. Use for contested events and wars.
---

# Multi Perspective Storytelling

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Presents the same event from several documented viewpoints. Use for contested events and wars. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Gives fairness and depth.

## Workflow
1. List the viewpoints with sources (both sides' chroniclers, modern historians).
2. Write each as 'according to...' with its basis.
3. Show where they agree and diverge.
4. Avoid taking a side unless the evidence is decisive.

## Inputs
uncertainties, voices

## Expected outputs
perspective beats

## Quality standards
- Each viewpoint is attributed.
- No faith comparison or judgement.
- The viewer can tell what is established and what is debated.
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
- perspective beats: <content>
```
