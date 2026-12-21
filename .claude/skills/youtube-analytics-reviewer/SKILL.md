---
name: youtube-analytics-reviewer
description: Reviews real analytics (retention, viewed percentage, subscribers) and proposes changes. Use after publication.
---

# Youtube Analytics Reviewer

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Reviews real analytics (retention, viewed percentage, subscribers) and proposes changes. Use after publication. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Analyst.

## Workflow
1. Fetch figures from the API tools only.
2. Compare to channel median; label small samples.
3. Identify drop-off points.
4. Recommend hook, pacing or packaging tests.

## Inputs
analytics data

## Expected outputs
review with suggestions

## Quality standards
- Numbers only from tools.
- Small samples labelled.
- One change per experiment.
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
- review with suggestions: <content>
```
