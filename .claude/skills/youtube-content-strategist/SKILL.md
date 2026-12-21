---
name: youtube-content-strategist
description: Plans series, cadence and topic order from performance and search data. Use for channel planning.
---

# Youtube Content Strategist

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans series, cadence and topic order from performance and search data. Use for channel planning. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Strategist.

## Workflow
1. Read the channel's published list and learnings file.
2. Propose the next topics with a search reason.
3. Mix formats and series.
4. Report uncertainty honestly.

## Inputs
channel data

## Expected outputs
topic plan

## Quality standards
- No invented analytics.
- Reasons cited.
- Policy-safe topics only.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If SEO data is unavailable say `SEO data NOT AVAILABLE` and use the context phrases only; never invent search volumes, analytics or competitor numbers; never publish without the explicit authorization recorded in the project's approval file.

## Repository integration
Repository anchor: `seo-research.yml` (autocomplete data), `shorts/titles.py` (unique titles), `video-meta.yml`, `docfilm.yml`; metadata fields live in script.json `packaging`.

## Integration with other skills
Works with: `youtube-metadata-generator`, `youtube-seo-researcher`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/youtube-package.md` as the base document. Output skeleton for this skill:

```
- topic plan: <content>
```
