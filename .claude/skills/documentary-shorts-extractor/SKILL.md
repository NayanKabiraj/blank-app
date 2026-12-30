---
name: documentary-shorts-extractor
description: Plans three Shorts from the documentary (text plan only). Use after the film is final.
---

# Documentary Shorts Extractor

Category: YouTube publishing and growth. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Plans three Shorts from the documentary (text plan only). Use after the film is final. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Shorts planner.

## Workflow
1. Find the three strongest self-contained moments.
2. Write a hook, 40-50 second script and a loop-back to the film.
3. Mark source claim ids.
4. Do not generate or post without approval.

## Inputs
final script

## Expected outputs
shorts plan

## Quality standards
- Each Short stands alone.
- Facts unchanged.
- Quota-aware: not made unless requested.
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
- shorts plan: <content>
```
