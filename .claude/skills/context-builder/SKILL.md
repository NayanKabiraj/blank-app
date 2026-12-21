---
name: context-builder
description: Supplies the political, geographic, cultural and economic background the viewer needs. Use when the story needs setting up before the action.
---

# Context Builder

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Supplies the political, geographic, cultural and economic background the viewer needs. Use when the story needs setting up before the action. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Explains why the events were possible.

## Workflow
1. Name the 3 background facts the viewer must know before the first turning point.
2. Source each as a claim; keep each to one or two narration lines.
3. Place them where the story needs them, not in an opening lecture.
4. Add a map scene where geography matters.

## Inputs
claims, outline

## Expected outputs
context beats (lines plus claim ids), map brief

## Quality standards
- Context never delays the hook beyond the cold open.
- Each context line is tied to a claim.
- Jargon is explained in plain words.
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
- context beats (lines plus claim ids): <content>
- map brief: <content>
```
