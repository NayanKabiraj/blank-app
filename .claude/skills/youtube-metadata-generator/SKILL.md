---
name: youtube-metadata-generator
description: Builds the whole metadata package: titles, description, tags, hashtags, pinned comment, community post. Use at publish.
---

# Youtube Metadata Generator

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Builds the whole metadata package: titles, description, tags, hashtags, pinned comment, community post. Use at publish. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Package builder.

## Workflow
1. Gather outputs of title, description, SEO and chapter skills.
2. Fill templates/youtube-package.md.
3. Validate lengths and rules.
4. Save as the project's youtube package.

## Inputs
all packaging outputs

## Expected outputs
youtube-package.md

## Quality standards
- All required fields present.
- Within YouTube limits.
- No claims beyond the film.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If SEO data is unavailable say `SEO data NOT AVAILABLE` and use the context phrases only; never invent search volumes, analytics or competitor numbers; never publish without the explicit authorization recorded in the project's approval file.

## Repository integration
Repository anchor: `seo-research.yml` (autocomplete data), `shorts/titles.py` (unique titles), `video-meta.yml`, `docfilm.yml`; metadata fields live in script.json `packaging`.

## Integration with other skills
Works with: `youtube-seo-researcher`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/youtube-package.md` as the base document. Output skeleton for this skill:

```
- youtube-package.md: <content>
```
