---
name: fact-checker
description: Checks every number, date, name and place in a script against the dossier. Use before narration is approved and again before export.
---

# Fact Checker

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Checks every number, date, name and place in a script against the dossier. Use before narration is approved and again before export. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Final gate between the script and the claims.

## Workflow
1. Extract every checkable statement from the narration with its line number.
2. Match each to a claim id; flag statements with no claim or a stronger wording than the claim allows.
3. Verify arithmetic (ages, spans, totals) independently.
4. Return a fact_check.md with pass or fail per line.

## Inputs
script lines, claim list

## Expected outputs
fact_check.md, list of lines to rewrite

## Quality standards
- Zero unsupported numbers in the final script.
- Hedged claims stay hedged in the narration (ho sakta hai, ek anuman ke mutabiq).
- Disputes are narrated as disputes.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
A source that will not open is recorded as NOT opened and never cited as read; a claim with one publisher stays PARTIALLY VERIFIED; when sources disagree record BOTH views in `uncertainties`; never fill a gap from memory. If fewer than 8 sources or 25 claims can be gathered, report the gap to the project manager instead of padding.

## Repository integration
Repository anchor: the `research` block of script.json (sources, claims with status, chronology, uncertainties, voices) checked by `python3 -m shorts.curiousdoc check script.json` and written out by `python3 -m shorts.curiousdoc research script.json <folder>`.

## Integration with other skills
Works with: `source-verification`, `timeline-builder`, `research-dossier-builder`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/research-template.md` as the base document. Output skeleton for this skill:

```
- fact_check.md: <content>
- list of lines to rewrite: <content>
```
