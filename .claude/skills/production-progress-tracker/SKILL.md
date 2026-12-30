---
name: production-progress-tracker
description: Reports progress per stage with percentages and blockers. Use for status requests.
---

# Production Progress Tracker

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Reports progress per stage with percentages and blockers. Use for status requests. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Progress reporter.

## Workflow
1. Read progress.json and the stage files.
2. Compute completed scenes, clips and checks.
3. List blockers and next actions.
4. Write progress.md.

## Inputs
project folder

## Expected outputs
progress.md

## Quality standards
- Only verified completion counts.
- Blockers named.
- No guessed percentages.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Stop at every approval checkpoint (paid generation, final export, publishing) and wait for an explicit yes recorded in the project's approval.json; a failed stage blocks the next stage; record failures in the progress log, never overwrite them.

## Repository integration
Repository anchor: `documentary-studio/automation/scripts/` (new_project, estimate_runtime, quality_report, validate_skills), GitHub Actions in `documentary-studio/automation/github-actions/`, and the existing workflows (`videoexpress.yml`, `docfilm.yml`).

## Integration with other skills
Works with: `documentary-project-manager`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- progress.md: <content>
```
