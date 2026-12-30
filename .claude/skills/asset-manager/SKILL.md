---
name: asset-manager
description: Keeps track of clips, audio, thumbnails and their sources. Use during production.
---

# Asset Manager

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Keeps track of clips, audio, thumbnails and their sources. Use during production. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Asset register.

## Workflow
1. Maintain assets.json (file, source, generator, date, scene).
2. Record library ids and raw links for clips.
3. Mark remade or replaced assets.
4. Never commit video files to git; keep links only.

## Inputs
generated assets

## Expected outputs
assets.json

## Quality standards
- Every scene maps to an asset.
- No MP4 in git.
- Replacements recorded.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Stop at every approval checkpoint (paid generation, final export, publishing) and wait for an explicit yes recorded in the project's approval.json; a failed stage blocks the next stage; record failures in the progress log, never overwrite them.

## Repository integration
Repository anchor: `documentary-studio/automation/scripts/` (new_project, estimate_runtime, quality_report, validate_skills), GitHub Actions in `documentary-studio/automation/github-actions/`, and the existing workflows (`videoexpress.yml`, `docfilm.yml`).

## Integration with other skills
Works with: `documentary-project-manager`, `production-progress-tracker`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- assets.json: <content>
```
