---
name: documentary-researcher
description: Leads the research phase of any documentary: scopes the question, gathers sources, and hands a dossier to the story team. Use at the start of every documentary project.
---

# Documentary Researcher

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Leads the research phase of any documentary: scopes the question, gathers sources, and hands a dossier to the story team. Use at the start of every documentary project. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Owns the research phase end to end and decides when the evidence is deep enough to write.

## Workflow
1. Restate the central question in one sentence and list what the viewer must learn.
2. Plan 8+ sources from 3+ publishers (encyclopedia, museum or university page, primary-source translation, scholar) and open them in parallel with web-fetch agents.
3. Extract claims with source ids, dates, numbers, names and places; note every disagreement.
4. Hand the claim list to fact-checker and the dossier to research-dossier-builder.

## Inputs
topic, language, runtime tier, series (history or wildlife)

## Expected outputs
research/sources.md, claims list, open questions list

## Quality standards
- At least 8 opened sources and 25 claims for a 10-minute film (more for longer tiers).
- Every claim carries a status: VERIFIED only with two independent publishers that were actually opened.
- Pages that failed to open are listed as NOT opened.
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
- research/sources.md: <content>
- claims list: <content>
- open questions list: <content>
```
