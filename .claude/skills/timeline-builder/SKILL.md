---
name: timeline-builder
description: Builds a dated chronology of the story and checks that the narration follows it. Use for any film with more than five dated events.
---

# Timeline Builder

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Builds a dated chronology of the story and checks that the narration follows it. Use for any film with more than five dated events. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Keeps cause and effect in the right order.

## Workflow
1. Collect dated events from claims (12+ for a 10-minute film).
2. Sort, resolve conflicting dates and note the variants.
3. Map each event to a chapter and a scene.
4. Flag anachronisms (an object or person present before its time).

## Inputs
claims

## Expected outputs
chronology.md, a scene-to-date map

## Quality standards
- Every date in the narration appears in the chronology.
- Conflicting dates are shown as ranges or noted.
- Order of narration matches order of events unless a flashback is announced.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
A source that will not open is recorded as NOT opened and never cited as read; a claim with one publisher stays PARTIALLY VERIFIED; when sources disagree record BOTH views in `uncertainties`; never fill a gap from memory. If fewer than 8 sources or 25 claims can be gathered, report the gap to the project manager instead of padding.

## Repository integration
Repository anchor: the `research` block of script.json (sources, claims with status, chronology, uncertainties, voices) checked by `python3 -m shorts.curiousdoc check script.json` and written out by `python3 -m shorts.curiousdoc research script.json <folder>`.

## Integration with other skills
Works with: `source-verification`, `fact-checker`, `research-dossier-builder`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/research-template.md` as the base document. Output skeleton for this skill:

```
- chronology.md: <content>
- a scene-to-date map: <content>
```
