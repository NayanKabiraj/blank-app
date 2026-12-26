---
name: research-dossier-builder
description: Compiles the final research dossier: sources, claims, chronology, uncertainties, voices. Use when research is complete.
---

# Research Dossier Builder

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Compiles the final research dossier: sources, claims, chronology, uncertainties, voices. Use when research is complete. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Produces the files that the rest of the pipeline reads.

## Workflow
1. Merge outputs of the researcher skills into the research block of script.json.
2. Run `python3 -m shorts.curiousdoc check` and fix the gaps.
3. Write research/sources.md, chronology.md, fact_check.md, historical_uncertainties.md with `curiousdoc research`.
4. Commit the files on the project's branch.

## Inputs
claims, sources, chronology, uncertainties, voices

## Expected outputs
four research files and a clean check report

## Quality standards
- All four files exist and are non-empty.
- Check report has no gaps or lists them honestly.
- Dossier is versioned with the script.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
A source that will not open is recorded as NOT opened and never cited as read; a claim with one publisher stays PARTIALLY VERIFIED; when sources disagree record BOTH views in `uncertainties`; never fill a gap from memory. If fewer than 8 sources or 25 claims can be gathered, report the gap to the project manager instead of padding.

## Repository integration
Repository anchor: the `research` block of script.json (sources, claims with status, chronology, uncertainties, voices) checked by `python3 -m shorts.curiousdoc check script.json` and written out by `python3 -m shorts.curiousdoc research script.json <folder>`.

## Integration with other skills
Works with: `source-verification`, `fact-checker`, `timeline-builder`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/research-template.md` as the base document. Output skeleton for this skill:

```
- four research files and a clean check report: <content>
```
