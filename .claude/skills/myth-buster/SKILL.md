---
name: myth-buster
description: Separates legend from record: popular stories, later embellishments and unproven claims. Use for famous stories with well-known but weak claims.
---

# Myth Buster

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Separates legend from record: popular stories, later embellishments and unproven claims. Use for famous stories with well-known but weak claims. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Turns legends into 'what we know vs what people say' beats.

## Workflow
1. List the popular claims about the story.
2. Trace each to its earliest source and its reliability.
3. Mark LEGEND or DISPUTED and write the evidence in one line.
4. Offer the beat as a counter-intuitive insight when it earns attention.

## Inputs
popular claims, sources

## Expected outputs
legend table, narration beats

## Quality standards
- Never debunk beliefs about faith; stay with factual history.
- State the evidence for and against.
- Keep the tone curious, not sneering.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
A source that will not open is recorded as NOT opened and never cited as read; a claim with one publisher stays PARTIALLY VERIFIED; when sources disagree record BOTH views in `uncertainties`; never fill a gap from memory. If fewer than 8 sources or 25 claims can be gathered, report the gap to the project manager instead of padding.

## Repository integration
Repository anchor: the `research` block of script.json (sources, claims with status, chronology, uncertainties, voices) checked by `python3 -m shorts.curiousdoc check script.json` and written out by `python3 -m shorts.curiousdoc research script.json <folder>`.

## Integration with other skills
Works with: `source-verification`, `fact-checker`, `timeline-builder`, `research-dossier-builder`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/research-template.md` as the base document. Output skeleton for this skill:

```
- legend table: <content>
- narration beats: <content>
```
