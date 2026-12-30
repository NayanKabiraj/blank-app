---
name: character-researcher
description: Researches the people in the story: roles, ages, titles, costume period, documented traits. Use when a person appears on screen or in narration.
---

# Character Researcher

Category: Research and fact verification. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Researches the people in the story: roles, ages, titles, costume period, documented traits. Use when a person appears on screen or in narration. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Gives the writers and visual directors grounded descriptions of real people.

## Workflow
1. List each named person and the sources that mention them.
2. Record only documented traits and actions; mark portraits and appearances as reconstruction.
3. Note titles, ranks, affiliations and correct name spellings in Hindi and English.
4. Provide a costume and equipment note per period without inventing certainty.

## Inputs
people list, claims

## Expected outputs
character sheet per person, name and pronunciation list

## Quality standards
- No invented personality or dialogue.
- Appearance notes are labelled reconstruction.
- Names are spelled consistently across script, labels and metadata.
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
- character sheet per person: <content>
- name and pronunciation list: <content>
```
