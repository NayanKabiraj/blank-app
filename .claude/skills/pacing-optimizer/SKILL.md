---
name: pacing-optimizer
description: Balances narration density, scene length and chapter rhythm for the runtime. Use when the film feels rushed or slow.
---

# Pacing Optimizer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Balances narration density, scene length and chapter rhythm for the runtime. Use when the film feels rushed or slow. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Tunes the rhythm.

## Workflow
1. Estimate each line's duration from word count and speaking speed.
2. Flag lines over 11 seconds and runs of same-length lines.
3. Mix short and long lines; add a breath line after dense facts.
4. Recompute total runtime against the target.

## Inputs
script lines, config/narration.yaml

## Expected outputs
pacing report with line-level fixes

## Quality standards
- No narration line over about 11 seconds.
- Total runtime within 5 percent of target.
- No four consecutive lines of the same length.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `story-hook-creator`, `chapter-architect`, `story-continuity-editor`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- pacing report with line-level fixes: <content>
```
