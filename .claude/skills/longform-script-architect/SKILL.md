---
name: longform-script-architect
description: Plans the structure of 8 to 60 minute documentaries: acts, chapters, runtime budget. Use before outlining any film longer than 8 minutes.
---

# Longform Script Architect

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans the structure of 8 to 60 minute documentaries: acts, chapters, runtime budget. Use before outlining any film longer than 8 minutes. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Allocates minutes, words and scenes across acts.

## Workflow
1. Pick the runtime tier (8-10, 15, 20, 30, 45 or 60 min) and compute word budget from config/narration.yaml.
2. Divide into acts and chapters with minute marks (about 8 chapters per 10 minutes, scaled up).
3. Reserve cold open, midpoint reversal, climax, legacy and closing line.
4. Write the outline file.

## Inputs
topic, tier, claim count

## Expected outputs
documentary-outline.md with minute marks and word budget

## Quality standards
- Word budget within 5 percent of the runtime target.
- Longer tiers add depth (new threads) not repetition.
- Each chapter maps to claims in the dossier.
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
- documentary-outline.md with minute marks and word budget: <content>
```
