---
name: youtube-thumbnail-optimizer
description: Produces three thumbnail concepts and generation prompts. Use with thumbnail-designer.
---

# Youtube Thumbnail Optimizer

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Produces three thumbnail concepts and generation prompts. Use with thumbnail-designer. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Thumbnail strategist.

## Workflow
1. Write three concepts (subject, text, colour).
2. Write generation prompts that avoid text in pictures.
3. Rank by clarity and promise.
4. Keep the chosen concept in `thumb`.

## Inputs
title, frames

## Expected outputs
three concepts and prompts

## Quality standards
- One subject per thumbnail.
- Under four words of text.
- No misleading imagery.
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
- three concepts and prompts: <content>
```
