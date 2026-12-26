---
name: youtube-description-writer
description: Writes the SEO description with the lesson, sources note and hashtags. Use at publish.
---

# Youtube Description Writer

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes the SEO description with the lesson, sources note and hashtags. Use at publish. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Description writer.

## Workflow
1. Open with the question and the film's lesson.
2. State what is disputed and that visuals are AI reconstructions.
3. Add chapters and 3-5 hashtags.
4. Add the AI-generated disclosure.

## Inputs
script, packaging

## Expected outputs
description text

## Quality standards
- First 150 characters carry the hook.
- AI disclosure present.
- Hashtags contextual.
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
- description text: <content>
```
