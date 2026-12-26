---
name: youtube-seo-researcher
description: Finds what people search for via autocomplete data; never invents numbers. Use when choosing topic, title and tags.
---

# Youtube Seo Researcher

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Finds what people search for via autocomplete data; never invents numbers. Use when choosing topic, title and tags. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
SEO analyst.

## Workflow
1. Dispatch seo-research.yml with up to 6 phrases as people type them (hl hi, gl IN).
2. Read data/seo/latest.json and list phrases with scores.
3. Choose tags from phrases that match the video's own content.
4. If it fails write 'SEO data NOT AVAILABLE'.

## Inputs
topic candidates

## Expected outputs
ranked phrases

## Quality standards
- Scores quoted exactly.
- No invented volume.
- Phrases are specific to the film.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If SEO data is unavailable say `SEO data NOT AVAILABLE` and use the context phrases only; never invent search volumes, analytics or competitor numbers; never publish without the explicit authorization recorded in the project's approval file.

## Repository integration
Repository anchor: `seo-research.yml` (autocomplete data), `shorts/titles.py` (unique titles), `video-meta.yml`, `docfilm.yml`; metadata fields live in script.json `packaging`.

## Integration with other skills
Works with: `youtube-metadata-generator`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/youtube-package.md` as the base document. Output skeleton for this skill:

```
- ranked phrases: <content>
```
