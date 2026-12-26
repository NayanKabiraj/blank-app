---
name: youtube-title-optimizer
description: Writes five title options with the best search phrase, under 65 characters. Use before publishing.
---

# Youtube Title Optimizer

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes five title options with the best search phrase, under 65 characters. Use before publishing. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Title strategy.

## Workflow
1. Pull autocomplete data from seo-research.yml.
2. Write five options (question, claim, curiosity, search phrase, series).
3. Check uniqueness with `python3 -m shorts.titles check`.
4. Recommend one and say why.

## Inputs
topic, SEO data

## Expected outputs
five titles and a pick

## Quality standards
- At most 65 characters.
- Promise matches content.
- Unique on the channel.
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
- five titles and a pick: <content>
```
