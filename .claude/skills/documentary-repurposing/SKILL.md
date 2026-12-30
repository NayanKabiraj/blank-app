---
name: documentary-repurposing
description: Repurposes the film into posts, community posts and social descriptions. Use after publication.
---

# Documentary Repurposing

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Repurposes the film into posts, community posts and social descriptions. Use after publication. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Repurposing.

## Workflow
1. Write a community post and short social descriptions.
2. Reuse verified facts only.
3. Add the AI disclosure.
4. Do not post without approval.

## Inputs
package, script

## Expected outputs
social copy

## Quality standards
- Matches the film.
- No new claims.
- Approval before posting.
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
- social copy: <content>
```
