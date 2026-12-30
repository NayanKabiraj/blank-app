---
name: production-cost-optimizer
description: Tracks credits and costs and suggests savings. Use before paid stages.
---

# Production Cost Optimizer

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Tracks credits and costs and suggests savings. Use before paid stages. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Cost control.

## Workflow
1. Estimate clip, voice and render costs from counts and the provider config.
2. Report the total before asking for approval.
3. Suggest keep_clips reuse and shorter tiers when over budget.
4. Record actuals after runs.

## Inputs
scene count, provider config

## Expected outputs
cost estimate and log

## Quality standards
- Estimate shown before approval.
- Actuals recorded.
- No invented prices: unknown prices are stated unknown.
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
- cost estimate and log: <content>
```
