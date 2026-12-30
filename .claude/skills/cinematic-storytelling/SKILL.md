---
name: cinematic-storytelling
description: Applies cinematic structure and imagery to documentary writing. Use to lift a flat script into a story with tension and rhythm.
---

# Cinematic Storytelling

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Applies cinematic structure and imagery to documentary writing. Use to lift a flat script into a story with tension and rhythm. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Brings scene thinking, contrast and payoff into the writing.

## Workflow
1. Identify the turning points and give each a concrete scene image.
2. Vary sentence length: short beats at tension, longer lines at release.
3. Plant a detail early that pays off late.
4. Cut explanation that the picture can carry.

## Inputs
draft script

## Expected outputs
revised lines with notes on what changed

## Quality standards
- Each chapter has one memorable image.
- No filler adjectives; use concrete nouns and numbers.
- Facts stay unchanged by style edits.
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
- revised lines with notes on what changed: <content>
```
