---
name: narrative-transition-writer
description: Writes the bridges between chapters and scenes. Use when a cut between places or years feels abrupt.
---

# Narrative Transition Writer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes the bridges between chapters and scenes. Use when a cut between places or years feels abrupt. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Gives smooth cause-and-effect handoffs.

## Workflow
1. Find each chapter boundary and what changes (time, place, viewpoint).
2. Write one-line bridges that state the cause (kyunki, isliye, natija).
3. Pair with the visual transition type.
4. Avoid repeating the same bridge phrase.

## Inputs
chapter drafts

## Expected outputs
bridge lines

## Quality standards
- No two adjacent bridges use the same phrase.
- Bridges carry information, not filler.
- Jumps in time state the year.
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
- bridge lines: <content>
```
