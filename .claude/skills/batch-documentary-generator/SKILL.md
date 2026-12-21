---
name: batch-documentary-generator
description: Prepares several documentaries as a queue with per-film approval. Use for planned series.
---

# Batch Documentary Generator

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Prepares several documentaries as a queue with per-film approval. Use for planned series. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Batch planner.

## Workflow
1. List the topics with tiers and series.
2. Create project folders for each.
3. Stage research first (free), pause before paid generation per film.
4. Respect VideoExpress's one-run-at-a-time limit.

## Inputs
topic list

## Expected outputs
batch plan

## Quality standards
- One film at a time through paid stages.
- Approvals per film.
- Duplicates rejected.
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
- batch plan: <content>
```
