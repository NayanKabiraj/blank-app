---
name: documentary-workflow-orchestrator
description: Runs the master pipeline stage by stage and stops at gates. Use as the single entry point (documentary-studio).
---

# Documentary Workflow Orchestrator

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Runs the master pipeline stage by stage and stops at gates. Use as the single entry point (documentary-studio). Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Orchestrates all stages: research to youtube package.

## Workflow
1. Read MASTER_WORKFLOW.md and the project manifest.
2. Run each stage's specialist skills in order and write the stage file.
3. Run the quality gate; stop if mandatory checks fail.
4. Stop at approval checkpoints (paid generation, final export, publishing).

## Inputs
project manifest

## Expected outputs
stage files and a status report

## Quality standards
- No skipped gates.
- Every stage produces files.
- No publishing without explicit approval.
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
- stage files and a status report: <content>
```
