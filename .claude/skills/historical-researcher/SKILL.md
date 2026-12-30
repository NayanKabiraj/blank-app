---
name: historical-researcher
description: Researches historical topics: verifies dates and places, collects multiple perspectives and conflicting interpretations. Use for Indian history, world history, wars, personalities and civilizations.
---

# Historical Researcher

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Researches historical topics: verifies dates and places, collects multiple perspectives and conflicting interpretations. Use for Indian history, world history, wars, personalities and civilizations. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Specialises documentary-researcher for history; the voice of caution about what is known versus claimed.

## Workflow
1. Identify primary chroniclers and modern historians; note each one's bias and distance from the events.
2. Build parallel accounts for contested events (numbers, causes, who did what) and label each source's view.
3. Separate established facts, disputed claims and later legend; mark legends LEGEND.
4. Record political and cultural context so the film explains why events happened, not only what happened.

## Inputs
topic, period, region

## Expected outputs
claims with statuses, an uncertainties list (what historians disagree about), named voices

## Quality standards
- Eyewitness numbers are reported as claims, never as fact, when modern estimates differ.
- No fabricated conversations; paraphrase chroniclers and name them.
- At least 4 historical uncertainties and 2 named voices per film.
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
- claims with statuses: <content>
- an uncertainties list (what historians disagree about): <content>
- named voices: <content>
```
