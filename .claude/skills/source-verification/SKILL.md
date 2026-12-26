---
name: source-verification
description: Rates the reliability of each source and the status of its claims. Use whenever a new source enters the dossier.
---

# Source Verification

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Rates the reliability of each source and the status of its claims. Use whenever a new source enters the dossier. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Decides which sources can carry weight and which claims stay provisional.

## Workflow
1. Classify the source (primary, scholarly, encyclopedic, popular, anonymous) and its publisher.
2. Check whether the page was fully read, truncated or only summarised by the fetch tool and say so.
3. Cross-check each key claim against a second independent publisher.
4. Assign VERIFIED, PARTIALLY VERIFIED, DISPUTED, LEGEND or UNVERIFIED.

## Inputs
source list, claim list

## Expected outputs
a source reliability table and updated claim statuses

## Quality standards
- VERIFIED needs two independent opened publishers.
- One publisher only means PARTIALLY VERIFIED at best; say so in the film notes.
- Truncated reads are disclosed.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
A source that will not open is recorded as NOT opened and never cited as read; a claim with one publisher stays PARTIALLY VERIFIED; when sources disagree record BOTH views in `uncertainties`; never fill a gap from memory. If fewer than 8 sources or 25 claims can be gathered, report the gap to the project manager instead of padding.

## Repository integration
Repository anchor: the `research` block of script.json (sources, claims with status, chronology, uncertainties, voices) checked by `python3 -m shorts.curiousdoc check script.json` and written out by `python3 -m shorts.curiousdoc research script.json <folder>`.

## Integration with other skills
Works with: `fact-checker`, `timeline-builder`, `research-dossier-builder`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/research-template.md` as the base document. Output skeleton for this skill:

```
- a source reliability table and updated claim statuses: <content>
```
